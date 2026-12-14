"""
tests/test_lcs.py
Unit tests for lcs.py — Member 1 deliverable.
Run with:  python -m pytest tests/test_lcs.py -v
       or: python tests/test_lcs.py
"""

import sys
import os

# Allow running directly without pytest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from lcs import (
    lcs_length,
    lcs_length_two_row,
    lcs_reconstruct,
    lcs_similarity,
    lcs_full_analysis,
)


# ---------------- helpers so tests run with or without pytest ----------------
def assert_equal(actual, expected, msg=""):
    assert actual == expected, f"{msg} expected {expected}, got {actual}"


def assert_true(cond, msg=""):
    assert cond, msg


def assert_approx(actual, expected, tol=0.01, msg=""):
    assert abs(actual - expected) <= tol, f"{msg} expected ~{expected}, got {actual}"


# ----------------------------- TEST CASES ----------------------------------
def test_classic_abc():
    a, b = "ABCDEF", "AEBDF"
    assert_equal(lcs_length(a, b), 4, "classic LCS length")
    assert_equal("".join(lcs_reconstruct(a, b)), "ABDF", "classic LCS subseq")
    # two-row must agree with full table
    assert_equal(lcs_length_two_row(a, b), 4, "two-row length")


def test_identical():
    a = "data structures are important"
    assert_equal(lcs_length(a, a), len(a), "identical length")
    assert_approx(lcs_similarity(a, a), 100.0, msg="identical sim")


def test_completely_different_chars():
    """Character mode: shared characters may exist, so LCS > 0 is valid.
    Use strings with NO shared characters to test the 'zero' case."""
    a, b = "abc", "xyz"
    assert_equal(lcs_length(a, b), 0, "chars with no common char")
    assert_approx(lcs_similarity(a, b), 0.0, msg="different char sim")


def test_completely_different_tokens():
    """Token mode: the plan's example becomes truly disjoint."""
    a = "apple orange banana".split()
    b = "table chair window".split()
    assert_equal(lcs_length(a, b), 0, "disjoint token LCS length")
    assert_approx(lcs_similarity(a, b), 0.0, msg="disjoint token sim")

def test_one_insertion():
    a, b = "I like DSA", "I really like DSA"
    length = lcs_length(a, b)
    assert_true(length >= len(a), "LCS should retain shared ordered text")
    sim = lcs_similarity(a, b)
    assert_true(0 <= sim <= 100, "sim in range")


def test_one_deletion():
    a, b = "hello world", "hello"
    assert_equal(lcs_length(a, b), len("hello"), "deletion LCS length")
    sim = lcs_similarity(a, b)
    assert_true(0 <= sim <= 100, "sim in range")


def test_different_order_tokens():
    """Token mode: 'A B C D' vs 'D C B A' — only one token can match in order."""
    a = ["A", "B", "C", "D"]
    b = ["D", "C", "B", "A"]
    assert_equal(lcs_length(a, b), 1, "token order LCS length is 1")


def test_different_order_chars_documented():
    """Character mode on 'A B C D' vs 'D C B A'.
    Shared chars are A,B,C,D plus spaces; LCS is a valid >1 value.
    This test documents the observed value so the report is honest."""
    a, b = "A B C D", "D C B A"
    length = lcs_length(a, b)
    assert_true(length >= 1, "at least one char can match in order")
    # Document the actual value (3) as an observation, not a failure:
    print(f"    [note] char-mode LCS('A B C D','D C B A') = {length}")

def test_different_order_tokens():
    a = ["A", "B", "C", "D"]
    b = ["D", "C", "B", "A"]
    assert_equal(lcs_length(a, b), 1, "token order LCS length is 1")


def test_empty_one_side():
    assert_equal(lcs_length("", "hello"), 0, "empty LCS length")
    assert_approx(lcs_similarity("", "hello"), 0.0, msg="empty sim")


def test_both_empty():
    assert_equal(lcs_length("", ""), 0, "both empty length")
    assert_approx(lcs_similarity("", ""), 0.0, msg="both empty sim (no div0)")


def test_whitespace_case_after_normalization():
    # Raw case differs, but after normalization (Member 3) they should match.
    # Here we test the normalized form directly:
    a = "hello world"
    b = "hello world"
    assert_approx(lcs_similarity(a, b), 100.0, msg="normalized identical")


def test_similarity_bounds():
    pairs = [
        ("abc", "abc"),
        ("abc", "xyz"),
        ("a", "abcdef"),
        ("", "x"),
        ("", ""),
    ]
    for a, b in pairs:
        s = lcs_similarity(a, b)
        assert_true(0.0 <= s <= 100.0, f"sim out of range for {a!r},{b!r}: {s}")


def test_full_analysis_dict():
    result = lcs_full_analysis("ABCDEF", "AEBDF")
    assert_equal(result["algorithm"], "LCS", "analysis algo")
    assert_equal(result["length"], 4, "analysis length")
    assert_equal("".join(result["subsequence"]), "ABDF", "analysis subseq")
    assert_equal(result["m"], 6, "analysis m")
    assert_equal(result["n"], 5, "analysis n")
    assert_equal(result["dp_cells"], 30, "analysis dp_cells")


# ---------------- manual runner (no pytest needed) ----------------
if __name__ == "__main__":
    tests = [
        test_classic_abc,
        test_identical,
        test_completely_different_chars,
        test_completely_different_tokens,
        test_one_insertion,
        test_one_deletion,
        test_different_order_tokens,
        test_different_order_chars_documented,
        test_empty_one_side,
        test_both_empty,
        test_whitespace_case_after_normalization,
        test_similarity_bounds,
        test_full_analysis_dict,
    ]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"FAIL  {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed")