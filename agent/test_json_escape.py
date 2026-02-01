#!/usr/bin/env python3
"""Test script to find JSON escape issues in Wikipedia content."""

import sys
sys.path.insert(0, '.')

from agent.tools.wikipedia_tools import get_article_sections
import json

def test_article(title: str):
    """Test an article for JSON escape issues."""
    print(f"\n=== Testing: {title} ===")

    result = get_article_sections(title, None)
    print(f"Raw result length: {len(result)}")

    # Try to parse as JSON
    try:
        data = json.loads(result)
        print(f"Initial JSON parse OK - {len(data.get('sections', []))} sections")
    except json.JSONDecodeError as e:
        print(f"INITIAL JSON PARSE ERROR: {e}")
        return False

    # Now simulate what the LLM does - it generates the content as a raw string
    # and the agent_executor tries to parse it
    # The issue is the LLM might not properly escape things

    # Check each section for problematic content
    for i, section in enumerate(data.get('sections', [])):
        content = section.get('content', '')
        title_text = section.get('title', '')

        # Check for patterns that cause issues when LLM embeds them
        problems = []

        # Double backslashes (our escaping) - these should be fine
        if '\\\\' in content:
            problems.append('has double backslashes')

        # Single backslashes followed by characters
        import re
        bad_escapes = re.findall(r'\\[^\\nrt"\\/bfu]', content)
        if bad_escapes:
            problems.append(f'has bad escape sequences: {bad_escapes[:5]}')

        if problems:
            print(f"Section {i} ({title_text[:30]}): {', '.join(problems)}")
            print(f"  Preview: {repr(content[:300])}")

    # Try the full round-trip: serialize the data, then imagine the LLM
    # embeds it in a response string
    try:
        serialized = json.dumps(data)
        # Parse it back
        json.loads(serialized)
        print("Full round-trip JSON OK")
    except Exception as e:
        print(f"Round-trip failed: {e}")
        return False

    return True

if __name__ == "__main__":
    # Test the problematic article
    test_article("Wikipedia:Unusual articles")

    # Also test a simpler article
    test_article("Python (programming language)")
