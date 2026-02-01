"""
A2UI Demo Agent - Wikipedia Tools

This module provides tools for browsing Wikipedia content using the
Wikipedia-API library for clean text extraction and proper encoding.

REST API is still used for search (not available in the library) and 
for fetching thumbnails/images.

Uses Wikipedia-API with ExtractFormat.WIKI for plain text (no HTML markup).
"""

import json
import logging
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Optional, Dict, List
from urllib.parse import quote

import httpx
import wikipediaapi
from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)

# Wikipedia REST API URLs (for search and thumbnails)
WIKIPEDIA_API = "https://en.wikipedia.org/api/rest_v1"
WIKIPEDIA_REST_API = "https://en.wikipedia.org/w/rest.php/v1"

# Singleton Wikipedia-API client
_wiki_client: Optional[wikipediaapi.Wikipedia] = None


def _get_wiki_client() -> wikipediaapi.Wikipedia:
    """Get or create the Wikipedia-API client singleton.
    
    Uses ExtractFormat.WIKI for plain text (no HTML/wikitext markup).
    This eliminates most text sanitization needs.
    """
    global _wiki_client
    if _wiki_client is None:
        _wiki_client = wikipediaapi.Wikipedia(
            user_agent="A2UI-Demo-Agent/1.0 (github.com/a2ui-prototype)",
            language="en",
            extract_format=wikipediaapi.ExtractFormat.WIKI
        )
    return _wiki_client


def _sanitize_text(text: str) -> str:
    """
    Light sanitization for LLM JSON safety.
    
    Wikipedia-API already provides clean text, but we still need to:
    1. Convert ASCII apostrophes to Unicode (LLM escapes ' as \\' which is invalid JSON)
    2. Remove any remaining control characters
    3. Normalize Unicode

    The LLM reads our tool output and embeds content into its JSON response.
    The LLM incorrectly escapes ASCII single quotes (') as \\' which is invalid JSON.
    which the LLM won't try to escape.
    """
    if not text:
        return ""

    # CRITICAL: Replace ASCII apostrophes with Unicode curly apostrophe
    # The LLM incorrectly escapes ' as \' which breaks JSON parsing
    # Unicode U+2019 looks identical but won't be escaped by the LLM
    text = text.replace("'", "\u2019")  # ASCII apostrophe -> Unicode curly
    text = text.replace("`", "\u2019")  # Backtick -> curly quote too

    # Remove backslashes entirely - they cause LLM JSON generation issues
    text = text.replace("\\", "")

    # Replace newlines and tabs with spaces (these are control characters in JSON)
    text = text.replace("\r\n", " ")
    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")
    text = text.replace("\f", " ")  # form feed
    text = text.replace("\v", " ")  # vertical tab
    text = text.replace("\b", "")   # backspace - remove entirely

    # Normalize Unicode dashes to ASCII
    text = text.replace("\u2013", "-")  # en-dash
    text = text.replace("\u2014", "-")  # em-dash
    text = text.replace("\u2010", "-")  # hyphen
    text = text.replace("\u2011", "-")  # non-breaking hyphen
    text = text.replace("\u2012", "-")  # figure dash
    text = text.replace("\u2015", "-")  # horizontal bar
    text = text.replace("\u2212", "-")  # minus sign

    # Normalize quotes (but keep our safe curly apostrophe)
    text = text.replace("\u201c", '"')  # left double quote
    text = text.replace("\u201d", '"')  # right double quote
    text = text.replace("\u2018", "\u2019")  # left single quote -> right

    # Replace double quotes with safe alternative to prevent JSON issues
    text = text.replace('"', '\u201d')  # Replace " with right double quote (safe)

    # Other Unicode normalization
    text = text.replace("\u2026", "...")  # ellipsis
    text = text.replace("\u2022", "-")  # bullet
    text = text.replace("\u00b7", "-")  # middle dot
    text = text.replace("\u00d7", "x")  # multiplication sign
    text = text.replace("\u00f7", "/")  # division sign
    text = text.replace("\u2248", "~")  # almost equal
    text = text.replace("\u2260", "!=")  # not equal
    text = text.replace("\u2264", "<=")  # less than or equal
    text = text.replace("\u2265", ">=")  # greater than or equal
    text = text.replace("\u2192", "->")  # right arrow
    text = text.replace("\u2190", "<-")  # left arrow
    text = text.replace("\u2194", "<->")  # left right arrow
    text = text.replace("\u00a7", "Section ")  # section sign
    text = text.replace("\u00b6", "")  # pilcrow
    text = text.replace("\u2020", "")  # dagger
    text = text.replace("\u2021", "")  # double dagger
    text = text.replace("\u00b0", " degrees")  # degree
    text = text.replace("\u2032", "\u2019")  # prime -> apostrophe
    text = text.replace("\u2033", '"')  # double prime

    # Remove ALL control characters (0x00-0x1F and 0x7F-0x9F)
    # These cause "Invalid control character" JSON errors
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text)

    # Replace Unicode line/paragraph separators with spaces (these are control chars in JSON context)
    text = text.replace("\u2028", " ")  # Line separator
    text = text.replace("\u2029", " ")  # Paragraph separator

    # Remove zero-width characters and other problematic Unicode (but not line separators - already handled)
    text = re.sub(r"[\u200b-\u200f\u202a-\u202f\u2060-\u206f\ufeff]", "", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# HTTP client timeout (increased for reliability)
TIMEOUT = 30.0

# Wikipedia requires a descriptive User-Agent header
# See: https://meta.wikimedia.org/wiki/User-Agent_policy
USER_AGENT = "A2UI-Demo-Agent/1.0 (https://github.com/a2ui; a2ui-demo@example.com) httpx/0.27"


def _fetch_json_sync(url: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Fetch JSON from a URL synchronously with error handling."""
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            response = client.get(
                url,
                params=params,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/json",
                }
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error fetching {url}: {e.response.status_code}")
        return None
    except httpx.RequestError as e:
        logger.error(f"Request error fetching {url}: {e}")
        return None
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        return None


def search_wikipedia(query: str, tool_context: ToolContext) -> str:
    """
    Search Wikipedia for articles matching a query.

    Call this tool when the user wants to find Wikipedia articles about a topic.
    Returns a list of matching articles with titles, descriptions, and thumbnails.

    Args:
        query: The search term to look for on Wikipedia
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing search results with title, description, and thumbnail
    """
    logger.info(f"--- TOOL CALLED: search_wikipedia ---")
    logger.info(f"  - Query: {query}")

    # Use the search endpoint at w/rest.php/v1
    url = f"{WIKIPEDIA_REST_API}/search/page"
    data = _fetch_json_sync(url, params={"q": query, "limit": 8})

    if not data or "pages" not in data:
        return json.dumps({
            "error": True,
            "message": f"No results found for '{query}'",
            "results": [],
        })

    results = []
    for page in data.get("pages", [])[:8]:  # Limit to 8 results
        result = {
            "title": _sanitize_text(page.get("title", "")),
            "description": _sanitize_text(page.get("description", "")),
            "excerpt": _sanitize_text(page.get("excerpt", "").replace('<span class="searchmatch">', "").replace("</span>", "")),
            "key": page.get("key", ""),
        }

        # Add thumbnail if available
        if page.get("thumbnail"):
            thumb_url = page["thumbnail"].get("url", "")
            # Ensure URL has protocol
            if thumb_url.startswith("//"):
                thumb_url = "https:" + thumb_url
            result["thumbnail"] = thumb_url

        results.append(result)

    return json.dumps({
        "error": False,
        "query": query,
        "count": len(results),
        "results": results,
    })


def get_article_summary(title: str, tool_context: ToolContext) -> str:
    """
    Get a summary of a Wikipedia article.

    Call this tool when the user wants to see a Wikipedia article summary.
    Returns the article title, extract text, thumbnail, and basic metadata.

    Args:
        title: The exact title of the Wikipedia article
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing article summary with title, extract, thumbnail, and metadata
    """
    logger.info(f"--- TOOL CALLED: get_article_summary ---")
    logger.info(f"  - Title: {title}")

    # Clean up the title: replace spaces with underscores, handle colons properly
    clean_title = title.strip().replace(" ", "_")
    encoded_title = quote(clean_title, safe="")
    url = f"{WIKIPEDIA_API}/page/summary/{encoded_title}"

    data = _fetch_json_sync(url)

    if not data:
        return json.dumps({
            "error": True,
            "message": f"Article '{title}' not found",
        })

    result = {
        "error": False,
        "title": _sanitize_text(data.get("title", title)),
        "description": _sanitize_text(data.get("description", "")),
        "extract": _sanitize_text(data.get("extract", "")),
        "extract_html": "",  # Skip HTML to avoid escaping issues
        "page_url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
    }

    # Add thumbnail if available
    if data.get("thumbnail"):
        result["thumbnail"] = data["thumbnail"].get("source", "")
        result["thumbnail_width"] = data["thumbnail"].get("width", 0)
        result["thumbnail_height"] = data["thumbnail"].get("height", 0)

    # Add original image if available
    if data.get("originalimage"):
        result["image"] = data["originalimage"].get("source", "")

    return json.dumps(result)


def get_article_sections(title: str, tool_context: ToolContext) -> str:
    """
    Get the sections of a Wikipedia article for detailed viewing.

    Call this tool when the user wants to read the full article with sections.
    Returns the article structure with section titles and content for Tabs rendering.

    Args:
        title: The exact title of the Wikipedia article
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing article sections with titles and content
    """
    logger.info(f"--- TOOL CALLED: get_article_sections ---")
    logger.info(f"  - Title: {title}")

    # First get the article summary for intro content
    summary_url = f"{WIKIPEDIA_API}/page/summary/{quote(title.replace(' ', '_'), safe='')}"
    summary_data = _fetch_json_sync(summary_url)

    # Get section list from MediaWiki API
    sections_url = "https://en.wikipedia.org/w/api.php"
    sections_data = _fetch_json_sync(sections_url, params={
        "action": "parse",
        "page": title,
        "prop": "sections",
        "format": "json"
    })

    if not sections_data or "parse" not in sections_data:
        return json.dumps({
            "error": True,
            "message": f"Article '{title}' not found",
        })

    parse_data = sections_data.get("parse", {})
    raw_sections = parse_data.get("sections", [])

    # Build sections list with top-level sections only (level 2)
    sections = []

    # Add intro/overview from summary
    if summary_data and summary_data.get("extract"):
        sections.append({
            "id": 0,
            "title": "Overview",
            "content": _sanitize_text(summary_data.get("extract", ""))[:2000],
        })

    # Add top-level sections (toclevel 1 = h2 headers)
    for section in raw_sections:
        if section.get("toclevel") == 1 and len(sections) < 7:
            # Get section content
            section_content_data = _fetch_json_sync(sections_url, params={
                "action": "parse",
                "page": title,
                "section": section.get("index"),
                "prop": "text",
                "format": "json"
            })

            content = ""
            if section_content_data and "parse" in section_content_data:
                html_content = section_content_data["parse"].get("text", {}).get("*", "")
                # Strip HTML tags for cleaner display
                content = re.sub(r"<[^>]+>", "", html_content)
                content = _sanitize_text(content)[:2000]

            sections.append({
                "id": section.get("index", len(sections)),
                "title": _sanitize_text(section.get("line", f"Section {len(sections)}")),
                "content": content if content else f"Content for {section.get('line', 'this section')}",
            })

    result = {
        "error": False,
        "title": _sanitize_text(parse_data.get("title", title)),
        "description": _sanitize_text(summary_data.get("description", "")) if summary_data else "",
        "sections": sections,
        "section_count": len(sections),
    }

    # Add image from summary if available
    if summary_data and summary_data.get("thumbnail"):
        result["image"] = summary_data["thumbnail"].get("source", "")

    return json.dumps(result)


def get_wikipedia_answer(query: str, tool_context: ToolContext) -> str:
    """
    Get a comprehensive Wikipedia answer for a user query.

    This is the PRIMARY tool for Wikipedia questions. It:
    1. Searches Wikipedia for the query (via REST API - search not in library)
    2. Automatically selects the top result
    3. Uses Wikipedia-API library for clean text extraction (no HTML)
    4. Returns combined data for rich display with executive summary

    The LLM should evaluate if the top result is relevant to the user's intent.
    If not relevant, suggest alternative_results to the user.

    Args:
        query: The user's question or search term
        tool_context: ADK tool context with session state (automatically injected)

    Returns:
        JSON string containing:
        - query: Original search query
        - title: Article title
        - description: Short article description
        - thumbnail: Article image URL
        - extract: Full article extract (for LLM to synthesize answer)
        - sections: Array of article sections with title and content
        - page_url: Link to Wikipedia article
        - alternative_results: Other search results if top doesn't match intent
    """
    logger.info(f"--- TOOL CALLED: get_wikipedia_answer ---")
    logger.info(f"  - Query: {query}")

    # Step 1: Search Wikipedia (REST API - library doesn't have search)
    url = f"{WIKIPEDIA_REST_API}/search/page"
    search_data = _fetch_json_sync(url, params={"q": query, "limit": 5})

    if not search_data or "pages" not in search_data or not search_data["pages"]:
        return json.dumps({
            "error": True,
            "message": f"No Wikipedia articles found for '{query}'",
            "query": query,
            "alternative_results": [],
        })

    pages = search_data["pages"]
    top_result = pages[0]
    top_title = top_result.get("title", "")

    logger.info(f"  - Top result: {top_title}")

    # Build alternative results (for fallback if top isn't relevant)
    alternative_results = []
    for page in pages[1:4]:  # Next 3 results
        alt = {
            "title": _sanitize_text(page.get("title", "")),
            "description": _sanitize_text(page.get("description", "")),
        }
        if page.get("thumbnail"):
            thumb_url = page["thumbnail"].get("url", "")
            if thumb_url.startswith("//"):
                thumb_url = "https:" + thumb_url
            alt["thumbnail"] = thumb_url
        alternative_results.append(alt)

    # Step 2: Fetch data in parallel - Wikipedia-API for text, REST API for thumbnail
    wiki_page = None
    summary_data = None  # For thumbnail/description from REST API

    def fetch_wiki_page():
        """Use Wikipedia-API for clean text extraction."""
        wiki = _get_wiki_client()
        return wiki.page(top_title)

    def fetch_summary_metadata():
        """REST API for thumbnail and page URL (not in Wikipedia-API)."""
        clean_title = top_title.strip().replace(" ", "_")
        encoded_title = quote(clean_title, safe="")
        url = f"{WIKIPEDIA_API}/page/summary/{encoded_title}"
        return _fetch_json_sync(url)

    with ThreadPoolExecutor(max_workers=2) as executor:
        future_page = executor.submit(fetch_wiki_page)
        future_meta = executor.submit(fetch_summary_metadata)

        for future in as_completed([future_page, future_meta]):
            if future == future_page:
                wiki_page = future.result()
            else:
                summary_data = future.result()

    # Check if page exists
    if wiki_page is None or not wiki_page.exists():
        return json.dumps({
            "error": True,
            "message": f"Could not fetch article '{top_title}'",
            "query": query,
            "alternative_results": alternative_results,
        })

    # Extract sections from Wikipedia-API (already clean text, no HTML!)
    sections = []

    # Add summary/overview as first section
    if wiki_page.summary:
        sections.append({
            "id": 0,
            "title": "Overview",
            "content": _sanitize_text(wiki_page.summary)[:2000],
        })

    # Extract top-level sections from Wikipedia-API (list of WikipediaPageSection objects)
    def extract_sections(section_list: List, max_sections: int = 5) -> List[Dict]:
        """Extract top-level sections from Wikipedia-API's section structure.
        
        Wikipedia-API returns a list of WikipediaPageSection objects with:
        - .title: Section title
        - .text: Section content (clean text, no HTML)
        - .sections: Nested subsections
        """
        extracted = []
        for section in section_list:
            if len(extracted) >= max_sections:
                break
            # Skip certain sections that are not useful
            if section.title.lower() in ["see also", "references", "external links", "notes", "further reading", "bibliography"]:
                continue
            # Get section text (already clean from Wikipedia-API!)
            content = section.text[:2000] if section.text else ""
            if content:
                extracted.append({
                    "id": len(sections) + len(extracted) + 1,
                    "title": _sanitize_text(section.title),
                    "content": _sanitize_text(content),
                })
        return extracted

    # Get sections from Wikipedia-API
    page_sections = extract_sections(wiki_page.sections, max_sections=5)
    sections.extend(page_sections)

    # Build final result
    result = {
        "error": False,
        "query": query,
        "title": _sanitize_text(wiki_page.title),
        "description": _sanitize_text(summary_data.get("description", "")) if summary_data else "",
        "extract": _sanitize_text(wiki_page.summary),
        "sections": sections,
        "section_count": len(sections),
        "page_url": f"https://en.wikipedia.org/wiki/{quote(top_title.replace(' ', '_'), safe='')}",
        "alternative_results": alternative_results,
    }

    # Add thumbnail if available (from REST API)
    if summary_data and summary_data.get("thumbnail"):
        result["thumbnail"] = summary_data["thumbnail"].get("source", "")

    # Add original image if available
    if summary_data and summary_data.get("originalimage"):
        result["image"] = summary_data["originalimage"].get("source", "")

    logger.info(f"  - Returning article '{result['title']}' with {len(sections)} sections (via Wikipedia-API)")
    return json.dumps(result)
