"""
A2UI Demo Agent - Wikipedia Tools

This module provides tools for browsing Wikipedia content. The LLM agent
can use these tools to search for articles, get summaries, and retrieve
article sections for rendering as rich A2UI components.

Uses Wikipedia's REST API for clean, structured responses with thumbnails.
"""

import json
import logging
import re
from typing import Any
from urllib.parse import quote

import httpx
from google.adk.tools.tool_context import ToolContext

logger = logging.getLogger(__name__)


def _sanitize_text(text: str) -> str:
    """
    Sanitize text content to prevent JSON escaping issues when embedded in A2UI responses.

    The LLM reads our tool output and embeds content into its JSON response.
    The LLM incorrectly escapes ASCII single quotes (') as \\' which is invalid JSON.
    We convert ASCII apostrophes to Unicode RIGHT SINGLE QUOTATION MARK (U+2019)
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

    # Replace newlines and tabs with spaces
    text = text.replace("\r\n", " ")
    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")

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

    # Remove control characters
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", text)

    # Remove zero-width characters
    text = re.sub(r"[\u200b-\u200f\u2028-\u202f\u2060-\u206f\ufeff]", "", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


# Wikipedia API endpoints
WIKIPEDIA_REST_API = "https://en.wikipedia.org/api/rest_v1"
WIKIPEDIA_API = "https://en.wikipedia.org/w/rest.php/v1"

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

    # Use the more reliable REST API search endpoint
    url = f"{WIKIPEDIA_API}/search/page"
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
    url = f"{WIKIPEDIA_REST_API}/page/summary/{encoded_title}"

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
    summary_url = f"{WIKIPEDIA_REST_API}/page/summary/{quote(title.replace(' ', '_'), safe='')}"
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
