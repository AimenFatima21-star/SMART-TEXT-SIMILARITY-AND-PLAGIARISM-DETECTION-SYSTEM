"""
Unit tests for edit_distance.py  (Member 2)
Run from the project folder with either:
    python -m pytest tests/test_edit_distance.py -v
    python -m unittest tests.test_edit_distance -v
"""
import os
import random
import sys
import unittest
from functools import lru_cache

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from edit_distance import (  # noqa: E402
    DELETE, INSERT, MATCH, SUBSTITUTE,
    analyze, apply_operations, edit_distance, edit_distance_optimized,
    edit_distance_table, edit_operations, edit_similarity,
)


def brute_force(a, b):
    """Plain recursive definition (exponential without the cache) - used
    only as an independent reference to check the DP answers."""
    @lru_cache(maxsize=None)
    def go(i, j):
        if i == 0:
            return j
        if j == 0:
            return i
        cost = 0 if a[i - 1] == b[j - 1] else 1
        return min(go(i - 1, j) + 1, go(i, j - 1) + 1, go(i - 1, j - 1) + cost)
    return go(len(a), len(b))


class TestKnownValues(unittest.TestCase):
    def test_classic_examples(self):
        cases = [
            ("kitten", "sitting", 3),
            ("flaw", "lawn", 2),
            ("intention", "execution", 5),
            ("sunday", "saturday", 3),
            ("abc", "abc", 0),
            ("abc", "", 3),
            ("", "abc", 3),
            ("", "", 0),
        ]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(edit_distance(a, b), expected)
                self.assertEqual(edit_distance_optimized(a, b), expected)

    def test_base_cases_in_table(self):
        dp = edit_distance_table("abc", "wxyz")
        self.assertEqual([row[0] for row in dp], [0, 1, 2, 3])
        self.assertEqual(dp[0], [0, 1, 2, 3, 4])


class TestPlanCases(unittest.TestCase):
    """Test cases from Section 15 of the project plan."""

    def test_identical(self):
        a = "data structures are important"
        self.assertEqual(edit_distance(a, a), 0)
        self.assertEqual(edit_similarity(a, a), 100.0)
        self.assertEqual(edit_similarity(a.split(), a.split()), 100.0)

    def test_completely_different_tokens(self):
        a, b = "apple orange banana".split(), "table chair window".split()
        self.assertEqual(edit_distance(a, b), 3)
        self.assertEqual(edit_similarity(a, b), 0.0)

    def test_one_insertion_tokens(self):
        a, b = "I like DSA".split(), "I really like DSA".split()
        r = analyze(a, b)
        self.assertEqual(r.distance, 1)
        self.assertEqual(r.insertions, 1)
        self.assertEqual(r.substitutions + r.deletions, 0)
        self.assertEqual(r.similarity, 75.0)

    def test_one_substitution_chars(self):
        r = analyze("cat", "cut")
        self.assertEqual(r.distance, 1)
        self.assertEqual(r.substitutions, 1)
        self.assertAlmostEqual(r.similarity, 100 * 2 / 3)

    def test_one_deletion_tokens(self):
        r = analyze("hello world".split(), "hello".split())
        self.assertEqual(r.distance, 1)
        self.assertEqual(r.deletions, 1)
        self.assertTrue(0 <= r.similarity <= 100)

    def test_different_order(self):
        a, b = "A B C D".split(), "D C B A".split()
        self.assertEqual(edit_distance(a, b), 4)
        self.assertEqual(edit_similarity(a, b), 0.0)

    def test_one_empty(self):
        self.assertEqual(edit_distance("", "hello"), 5)
        self.assertEqual(edit_similarity("", "hello"), 0.0)

    def test_both_empty_not_applicable(self):
        self.assertEqual(edit_distance("", ""), 0)
        self.assertIsNone(edit_similarity("", ""))   # no division by zero
        self.assertIsNone(analyze([], []).similarity)

    def test_case_is_not_normalised_here(self):
        # Normalisation is preprocessing.py's job; this module compares as-is.
        self.assertEqual(edit_distance("Hello World", "hello world"), 2)
        self.assertEqual(edit_distance("hello world", "hello world"), 0)


class TestOperations(unittest.TestCase):
    def test_kitten_sitting_ops(self):
        r = analyze("kitten", "sitting")
        self.assertEqual((r.substitutions, r.insertions, r.deletions), (2, 1, 0))
        self.assertEqual(r.matches, 4)

    def test_ops_cost_equals_distance(self):
        for a, b in [("kitten", "sitting"), ("intention", "execution"),
                     ("", "abc"), ("abc", ""), ("flaw", "lawn")]:
            with self.subTest(a=a, b=b):
                ops = edit_operations(a, b)
                cost = sum(op.op != MATCH for op in ops)
                self.assertEqual(cost, edit_distance(a, b))

    def test_ops_transform_a_into_b(self):
        for a, b in [("kitten", "sitting"), ("sunday", "saturday"),
                     ("intention", "execution")]:
            with self.subTest(a=a, b=b):
                self.assertEqual("".join(apply_operations(a, edit_operations(a, b))), b)

    def test_indices_are_consistent(self):
        a, b = "the cat sat".split(), "the dog sat down".split()
        for op in edit_operations(a, b):
            if op.op in (MATCH, SUBSTITUTE, DELETE):
                self.assertEqual(a[op.a_index], op.a_item)
            if op.op in (MATCH, SUBSTITUTE, INSERT):
                self.assertEqual(b[op.b_index], op.b_item)

    def test_analyze_without_operations(self):
        r = analyze("kitten", "sitting", with_operations=False)
        self.assertEqual(r.distance, 3)
        self.assertEqual(r.operations, [])


class TestProperties(unittest.TestCase):
    """Random tests against the brute-force definition and metric rules."""

    def setUp(self):
        self.rng = random.Random(42)

    def rand(self, alphabet="abc", max_len=8):
        return "".join(self.rng.choice(alphabet)
                       for _ in range(self.rng.randint(0, max_len)))

    def test_matches_brute_force(self):
        for _ in range(300):
            a, b = self.rand(), self.rand()
            self.assertEqual(edit_distance(a, b), brute_force(a, b), (a, b))

    def test_optimized_equals_full(self):
        for _ in range(300):
            a, b = self.rand("abcd", 15), self.rand("abcd", 15)
            self.assertEqual(edit_distance_optimized(a, b), edit_distance(a, b))

    def test_metric_properties(self):
        for _ in range(200):
            a, b, c = self.rand(), self.rand(), self.rand()
            d = edit_distance
            self.assertEqual(d(a, b), d(b, a))                      # symmetry
            self.assertLessEqual(d(a, c), d(a, b) + d(b, c))        # triangle
            self.assertLessEqual(d(a, b), max(len(a), len(b)))      # upper bound
            self.assertGreaterEqual(d(a, b), abs(len(a) - len(b)))  # lower bound
            self.assertEqual(d(a, b) == 0, a == b)

    def test_similarity_in_range(self):
        for _ in range(200):
            a, b = self.rand(), self.rand()
            s = edit_similarity(a, b)
            if a or b:
                self.assertTrue(0.0 <= s <= 100.0)

    def test_random_ops_round_trip(self):
        for _ in range(200):
            a, b = self.rand("abcd", 12), self.rand("abcd", 12)
            self.assertEqual("".join(apply_operations(a, edit_operations(a, b))), b)


if __name__ == "__main__":
    unittest.main(verbosity=2)
