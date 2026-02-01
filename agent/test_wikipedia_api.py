#!/usr/bin/env python3
"""Test Wikipedia API connectivity and tools."""

import json
import sys
sys.path.insert(0, "/Users/romankaliupin/Documents/GitHub/a2ui-prototype/agent")

from unittest.mock import MagicMock
from agent.tools.wikipedia_tools import search_wikipedia, get_article_summary, get_article_sections


def test_search():
    """Test Wikipedia search."""
    print("Test 1: Search Wikipedia (quantum physics)")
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


if __name__ == "__main__":
    print("=" * 50)
    print("Wikipedia Tools Test")
    print("=" * 50)

    results = []
    results.append(("Search", test_search()))
    results.append(("Article Summary", test_article_summary()))
    results.append(("Article Sections", test_article_sections()))

    print("\n" + "=" * 50)
    print("Results:")
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name}: {status}")

    all_passed = all(r[1] for r in results)
    print("=" * 50)
    if all_passed:
        print("All tests passed!")
        sys.exit(0)
    else:
        print("Some tests failed!")
        sys.exit(1)
