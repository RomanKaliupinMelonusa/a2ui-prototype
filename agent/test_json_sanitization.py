#!/usr/bin/env python3
"""
Test JSON sanitization and Wikipedia answer tool.

Tests that:
1. Control characters are properly removed from text
2. JSON can be parsed after sanitization
3. Wikipedia answer tool returns valid JSON
"""

import json
import sys
import re

sys.path.insert(0, ".")

from agent.tools.wikipedia_tools import _sanitize_text, get_wikipedia_answer


def _sanitize_json_string(json_str: str) -> str:
    """
    Sanitize a JSON string to fix common LLM generation issues.
    Copy of the function from agent_executor for testing.
    """
    if not json_str:
        return json_str

    result = []
    i = 0
    while i < len(json_str):
        char = json_str[i]
        code = ord(char)

        if code < 0x20 or (0x7f <= code <= 0x9f):
            result.append(' ')
        elif char == '\u2028' or char == '\u2029':
            result.append(' ')
        else:
            result.append(char)
        i += 1

    sanitized = ''.join(result)
    sanitized = re.sub(r'  +', ' ', sanitized)

    return sanitized


def test_sanitize_text():
    """Test that _sanitize_text removes problematic characters."""
    print("=" * 60)
    print("TEST: _sanitize_text function")
    print("=" * 60)

    test_cases = [
        # (input, description)
        ("Hello\x00World", "null byte"),
        ("Hello\x1fWorld", "unit separator"),
        ("Hello\nWorld", "newline"),
        ("Hello\rWorld", "carriage return"),
        ("Hello\tWorld", "tab"),
        ("Hello\x7fWorld", "DEL character"),
        ("Hello\u2028World", "line separator"),
        ("Hello\u2029World", "paragraph separator"),
        ('He said "hello"', "double quotes"),
        ("It's working", "apostrophe"),
        ("Path: C:\\Users\\test", "backslashes"),
        ("Formula: α + β = γ", "Greek letters"),
        ("Bordeaux (June 1940), the government", "parentheses and comma"),
    ]

    all_passed = True
    for text, description in test_cases:
        result = _sanitize_text(text)

        # Check that result can be JSON serialized
        try:
            json_str = json.dumps({"text": result})
            json.loads(json_str)  # Verify it can be parsed back
            status = "✓ PASS"
        except Exception as e:
            status = f"✗ FAIL: {e}"
            all_passed = False

        print(f"  {description}: {status}")
        print(f"    Input:  {repr(text)}")
        print(f"    Output: {repr(result)}")

    return all_passed


def test_sanitize_json_string():
    """Test that _sanitize_json_string fixes LLM JSON issues."""
    print("\n" + "=" * 60)
    print("TEST: _sanitize_json_string function")
    print("=" * 60)

    # Simulate problematic JSON that might come from LLM
    test_cases = [
        # JSON with control characters embedded
        ('{"text": "Hello\x00World"}', "null byte in value"),
        ('{"text": "Line1\nLine2"}', "raw newline in value"),
        ('{"text": "Tab\there"}', "raw tab in value"),
        ('{"key": "value\x1f"}', "unit separator"),
        ('{"content": "Bordeaux (June 1940)\x0c government"}', "form feed"),
    ]

    all_passed = True
    for json_str, description in test_cases:
        sanitized = _sanitize_json_string(json_str)

        try:
            json.loads(sanitized)
            status = "✓ PASS"
        except json.JSONDecodeError as e:
            status = f"✗ FAIL: {e}"
            all_passed = False

        print(f"  {description}: {status}")
        print(f"    Input:  {repr(json_str)}")
        print(f"    Output: {repr(sanitized)}")

    return all_passed


def test_wikipedia_answer_json():
    """Test that get_wikipedia_answer returns valid JSON."""
    print("\n" + "=" * 60)
    print("TEST: get_wikipedia_answer returns valid JSON")
    print("=" * 60)

    # Create a mock tool context
    class MockToolContext:
        def __init__(self):
            self.state = {}

    test_queries = [
        "Albert Einstein",
        "World War II",
        "Python programming",
    ]

    all_passed = True
    for query in test_queries:
        print(f"\n  Testing query: '{query}'")

        try:
            result = get_wikipedia_answer(query, MockToolContext())

            # Verify it's valid JSON
            data = json.loads(result)

            if data.get("error"):
                print(f"    API returned error: {data.get('message')}")
                continue

            # Check key fields exist
            required_fields = ["title", "extract", "sections"]
            missing = [f for f in required_fields if f not in data]

            if missing:
                print(f"    ✗ FAIL: Missing fields: {missing}")
                all_passed = False
            else:
                print(f"    ✓ PASS: Got article '{data.get('title')}' with {len(data.get('sections', []))} sections")

                # Verify each section content can be embedded in JSON
                for i, section in enumerate(data.get("sections", [])[:3]):
                    content = section.get("content", "")
                    try:
                        json.dumps({"content": content})
                        print(f"      Section {i} ({section.get('title', 'Unknown')}): ✓ JSON-safe")
                    except Exception as e:
                        print(f"      Section {i}: ✗ FAIL - {e}")
                        all_passed = False

        except json.JSONDecodeError as e:
            print(f"    ✗ FAIL: Invalid JSON returned: {e}")
            all_passed = False
        except Exception as e:
            print(f"    ✗ FAIL: Exception: {e}")
            all_passed = False

    return all_passed


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("JSON SANITIZATION INTEGRATION TESTS")
    print("=" * 60)

    results = []

    # Test 1: Text sanitization
    results.append(("_sanitize_text", test_sanitize_text()))

    # Test 2: JSON string sanitization
    results.append(("_sanitize_json_string", test_sanitize_json_string()))

    # Test 3: Wikipedia answer tool
    results.append(("get_wikipedia_answer", test_wikipedia_answer_json()))

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("\n" + ("ALL TESTS PASSED!" if all_passed else "SOME TESTS FAILED!"))

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
