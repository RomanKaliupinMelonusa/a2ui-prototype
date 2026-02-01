#!/usr/bin/env python3
"""Test Wikipedia API connectivity and tools (with Wikipedia-API library)."""

import json
import sys
sys.path.insert(0, "/Users/romankaliupin/Documents/GitHub/a2ui-prototype/agent")

from unittest.mock import MagicMock
from agent.tools.wikipedia_tools import (
    search_wikipedia, 
    get_article_summary, 
    get_article_sections,
    get_wikipedia_answer,
    _get_wiki_client
)


def test_wiki_client():
    """Test Wikipedia-API client creation and page fetch."""
    print("Test 0: Wikipedia-API Client (Python programming language)")
    try:
        wiki = _get_wiki_client()
        page = wiki.page("Python (programming language)")
        
        if not page.exists():
            print("  ❌ Page does not exist")
            return False
        
        print(f"  ✅ Client: {type(wiki).__name__}")
        print(f"     Title: {page.title}")
        print(f"     Summary: {len(page.summary)} chars")
        print(f"     Sections: {len(page.sections)}")
        
        # Verify clean text (no HTML)
        if '<' in page.summary or '>' in page.summary:
            print("  ⚠ WARNING: Summary may contain HTML")
        else:
            print("  ✅ Clean text (no HTML tags)")
        
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_search():
    """Test Wikipedia search."""
    print("\nTest 1: Search Wikipedia (quantum physics)")
    mock_context = MagicMock()
    result = search_wikipedia("quantum physics", mock_context)
    data = json.loads(result)

    if data.get("error"):
        print(f"  ❌ Error: {data.get('message')}")
        return False

    print(f"  ✅ Found {data.get('count')} results")
    for r in data.get("results", [])[:3]:
        print(f"    - {r.get('title')}: {r.get('description', 'N/A')[:50]}")
    return True


def test_article_summary():
    """Test article summary."""
    print("\nTest 2: Get Article Summary (Albert Einstein)")
    mock_context = MagicMock()
    result = get_article_summary("Albert Einstein", mock_context)
    data = json.loads(result)

    if data.get("error"):
        print(f"  ❌ Error: {data.get('message')}")
        return False

    print(f"  ✅ Title: {data.get('title')}")
    print(f"     Description: {data.get('description')}")
    print(f"     Extract: {data.get('extract', '')[:100]}...")
    print(f"     Thumbnail: {'Yes' if data.get('thumbnail') else 'No'}")
    return True


def test_article_sections():
    """Test article sections."""
    print("\nTest 3: Get Article Sections (Python programming language)")
    mock_context = MagicMock()
    result = get_article_sections("Python (programming language)", mock_context)
    data = json.loads(result)

    if data.get("error"):
        print(f"  ❌ Error: {data.get('message')}")
        return False

    print(f"  ✅ Title: {data.get('title')}")
    print(f"     Sections: {data.get('section_count')}")
    for s in data.get("sections", [])[:3]:
        print(f"    - {s.get('title')}: {len(s.get('content', ''))} chars")
    return True


def test_get_wikipedia_answer():
    """Test get_wikipedia_answer with Wikipedia-API integration."""
    print("\nTest 4: Get Wikipedia Answer - World War II (uses Wikipedia-API)")
    mock_context = MagicMock()
    result = get_wikipedia_answer("World War II", mock_context)
    
    # Verify JSON is valid
    try:
        data = json.loads(result)
    except json.JSONDecodeError as e:
        print(f"  ❌ JSON parse error: {e}")
        return False
    
    if data.get("error"):
        print(f"  ❌ Error: {data.get('message')}")
        return False
    
    print(f"  ✅ Title: {data.get('title')}")
    print(f"     Query: {data.get('query')}")
    print(f"     Sections: {data.get('section_count')}")
    print(f"     Thumbnail: {'Yes' if data.get('thumbnail') else 'No'}")
    print(f"     Alternatives: {len(data.get('alternative_results', []))}")
    
    for s in data.get('sections', [])[:3]:
        print(f"    - [{s['id']}] {s['title']}: {len(s['content'])} chars")
    
    # Verify JSON round-trip
    try:
        json.dumps(data)
        print("  ✅ JSON round-trip successful")
    except Exception as e:
        print(f"  ❌ JSON round-trip failed: {e}")
        return False
    
    return True


if __name__ == "__main__":
    print("=" * 50)
    print("Wikipedia Tools Test (with Wikipedia-API)")
    print("=" * 50)

    results = []
    results.append(("Wikipedia-API Client", test_wiki_client()))
    results.append(("Search", test_search()))
    results.append(("Article Summary", test_article_summary()))
    results.append(("Article Sections", test_article_sections()))
    results.append(("Get Wikipedia Answer", test_get_wikipedia_answer()))

    print("\n" + "=" * 50)
    print("Results:")
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name}: {status}")
    
    # Exit with appropriate code
    all_passed = all(p for _, p in results)
    print("=" * 50)
    print("ALL TESTS PASSED" if all_passed else "SOME TESTS FAILED")
    sys.exit(0 if all_passed else 1)

    all_passed = all(r[1] for r in results)
    print("=" * 50)
    if all_passed:
        print("All tests passed!")
        sys.exit(0)
    else:
        print("Some tests failed!")
        sys.exit(1)
