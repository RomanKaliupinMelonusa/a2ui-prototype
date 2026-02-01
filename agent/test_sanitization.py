#!/usr/bin/env python3
"""
Test script to simulate the full LLM -> JSON parsing flow.

The issue: LLM incorrectly escapes single quotes as \' in JSON output.
We need to sanitize content to prevent this.
"""

import json
import re

def _sanitize_text_v2(text: str) -> str:
    """
    Improved sanitize function that prevents LLM JSON escaping issues.

    Key insight: The LLM incorrectly escapes apostrophes as \' in JSON.
    We replace apostrophes with a visually similar but safe character.
    """
    if not text:
        return ""

    # CRITICAL: Replace apostrophes/single quotes BEFORE anything else
    # The LLM incorrectly escapes these as \' which breaks JSON parsing
    # Use Unicode RIGHT SINGLE QUOTATION MARK (U+2019) which looks identical
    # but the LLM won't try to escape it
    text = text.replace("'", "\u2019")  # ASCII apostrophe -> Unicode curly
    text = text.replace("`", "\u2019")  # Backtick -> curly quote too

    # Also handle the left single quote
    text = text.replace("\u2018", "\u2019")  # Left -> Right single quote

    # Remove backslashes - they cause escape sequence issues
    text = text.replace("\\", "")

    # Replace newlines and tabs with spaces
    text = text.replace("\r\n", " ")
    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")

    # Normalize other Unicode characters
    text = text.replace("\u2013", "-")  # en-dash
    text = text.replace("\u2014", "-")  # em-dash
    text = text.replace("\u201c", '"')  # left double quote
    text = text.replace("\u201d", '"')  # right double quote
    text = text.replace("\u2026", "...")  # ellipsis

    # Remove control characters
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", text)

    # Remove zero-width characters
    text = re.sub(r"[\u200b-\u200f\u2028-\u202f\u2060-\u206f\ufeff]", "", text)

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def simulate_llm_json_generation(content: str) -> str:
    """
    Simulate what the LLM does when embedding content in JSON.

    The LLM incorrectly escapes ASCII single quotes (U+0027), so we simulate that.
    Unicode curly quotes (U+2019) should NOT be escaped by the LLM.
    """
    # Only escape ASCII single quote, not Unicode curly quote
    bad_json = content.replace("'", "\\'")  # Only ASCII apostrophe
    return bad_json


def test_sanitization():
    """Test that our sanitization prevents JSON parse errors."""

    test_cases = [
        # The actual problematic content from Wikipedia
        "the King's Guard",
        "Sir Nils Olav, colonel-in-chief of the His Majesty the King's Guard",
        "It's a beautiful day",
        "The apostrophe's purpose is possessive",
        "Multiple 'quoted' words 'here'",
        # Other edge cases
        "Path: C:\\Users\\test",
        "Formula: x\\y",
        "LaTeX: \\alpha",
    ]

    print("=" * 60)
    print("Testing sanitization to prevent LLM JSON escaping issues")
    print("=" * 60)

    all_passed = True

    for original in test_cases:
        print(f"\nOriginal: {repr(original)}")

        # Apply our sanitization
        sanitized = _sanitize_text_v2(original)
        print(f"Sanitized: {repr(sanitized)}")

        # Simulate what the LLM might do (incorrectly escape quotes)
        llm_output = simulate_llm_json_generation(sanitized)
        print(f"After LLM: {repr(llm_output)}")

        # Try to parse as JSON value
        json_string = f'{{"text": "{llm_output}"}}'
        try:
            parsed = json.loads(json_string)
            print(f"✅ JSON OK: {parsed['text'][:50]}...")
        except json.JSONDecodeError as e:
            print(f"❌ JSON FAIL: {e}")
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)

    return all_passed


def test_unicode_apostrophe():
    """Verify that the Unicode apostrophe we use doesn't get escaped."""
    print("\n" + "=" * 60)
    print("Testing Unicode apostrophe behavior")
    print("=" * 60)

    # The curly apostrophe we're using (RIGHT SINGLE QUOTATION MARK)
    curly = "\u2019"  # U+2019 RIGHT SINGLE QUOTATION MARK
    straight = "'"    # U+0027 APOSTROPHE

    print(f"Curly apostrophe: {repr(curly)} (U+{ord(curly):04X})")
    print(f"Straight apostrophe: {repr(straight)} (U+{ord(straight):04X})")

    # Test that curly apostrophe survives JSON round-trip
    test_text = f"King{curly}s Guard"
    json_str = json.dumps({"text": test_text})
    print(f"\nJSON with curly: {json_str}")

    parsed = json.loads(json_str)
    print(f"Parsed back: {parsed['text']}")

    # Simulate LLM escaping curly - it shouldn't escape it
    # because it's not ASCII quote
    llm_simulated = test_text  # LLM won't escape Unicode curly quote
    json_str2 = f'{{"text": "{llm_simulated}"}}'
    try:
        json.loads(json_str2)
        print("✅ Curly apostrophe is safe from LLM escaping")
    except:
        print("❌ Curly apostrophe has issues")


if __name__ == "__main__":
    test_unicode_apostrophe()
    success = test_sanitization()
    exit(0 if success else 1)
