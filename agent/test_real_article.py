#!/usr/bin/env python3
"""Quick test of the actual Wikipedia article that's causing issues."""

import sys
sys.path.insert(0, '.')

import json
from agent.tools.wikipedia_tools import get_article_sections, _sanitize_text

def test_real_article():
    """Test with the actual problematic article."""
    print("=" * 60)
    print("Testing: Wikipedia:Unusual articles")
    print("=" * 60)

    # Get the article sections
    result = get_article_sections("Wikipedia:Unusual articles", None)

    # Parse the result
    data = json.loads(result)
    print(f"\nGot {len(data.get('sections', []))} sections")

    # Check each section for ASCII apostrophes
    for i, section in enumerate(data.get('sections', [])):
        content = section.get('content', '')
        title = section.get('title', '')

        # Check for ASCII apostrophe (the problematic char)
        if "'" in content or "'" in title:
            print(f"\n❌ Section {i} ({title[:30]}) contains ASCII apostrophe!")
            # Find and show the problematic text
            for match in ["'s", "'t", "'d", "'re", "'ve", "'ll"]:
                if match in content:
                    idx = content.find(match)
                    print(f"   Found: ...{content[max(0,idx-20):idx+20]}...")
            return False

        # Check for Unicode apostrophe (the safe char)
        if "\u2019" in content:
            print(f"✅ Section {i} ({title[:30]}) has Unicode apostrophe (safe)")

    print("\n" + "=" * 60)
    print("✅ All content uses safe Unicode apostrophe")
    print("=" * 60)

    # Now simulate what happens when LLM embeds this in JSON
    print("\nSimulating LLM JSON embedding...")

    # Take a section with apostrophes and simulate LLM escaping ASCII quotes
    for section in data.get('sections', []):
        content = section.get('content', '')
        # Simulate LLM incorrectly escaping ASCII apostrophes
        llm_output = content.replace("'", "\\'")  # This is what LLM does wrong

        # Try to parse as JSON
        json_str = f'{{"text": "{llm_output}"}}'
        try:
            json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"❌ JSON parse would fail: {e}")
            return False

    print("✅ LLM simulation passed - no JSON parse errors!")
    return True


if __name__ == "__main__":
    success = test_real_article()
    exit(0 if success else 1)
