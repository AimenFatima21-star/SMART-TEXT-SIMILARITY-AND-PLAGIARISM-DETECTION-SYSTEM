import re
import unittest
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from benchmark import (
    compute_lcs_length,
    compute_edit_distance,
    calculate_lcs_similarity,
    calculate_edit_similarity
)

def preprocess_text(text):
    """Consistent normalization policy: lowercase and collapse repeated whitespace."""
    if not text or not text.strip():
        return []
    cleaned = re.sub(r"\s+", " ", text.strip().lower())
    return cleaned.split()

def evaluate_pair(doc_a, doc_b, mode="token"):
    """End-to-end integration pipeline: Validation -> Preprocessing -> DP -> Similarity."""
    if not doc_a.strip() and not doc_b.strip():
        return {"status": "INVALID_BOTH_EMPTY", "lcs_sim": None, "edit_sim": None}
    if not doc_a.strip() or not doc_b.strip():
        return {"status": "WARNING_ONE_EMPTY", "lcs_sim": 0.0, "edit_sim": 0.0}

    if mode == "char":
        seq_a = list(re.sub(r"\s+", " ", doc_a.strip().lower()))
        seq_b = list(re.sub(r"\s+", " ", doc_b.strip().lower()))
    else:
        seq_a = preprocess_text(doc_a)
        seq_b = preprocess_text(doc_b)

    m, n = len(seq_a), len(seq_b)
    lcs_len = compute_lcs_length(seq_a, seq_b)
    edit_dist = compute_edit_distance(seq_a, seq_b)

    return {
        "status": "OK",
        "lcs_len": lcs_len,
        "edit_dist": edit_dist,
        "lcs_sim": round(calculate_lcs_similarity(lcs_len, m, n), 2),
        "edit_sim": round(calculate_edit_similarity(edit_dist, m, n), 2)
    }

class TestSmartTextSimilarity(unittest.TestCase):
    def test_identical_inputs(self):
        res = evaluate_pair("data structures are important", "data structures are important")
        self.assertEqual(res["lcs_sim"], 100.0)
        self.assertEqual(res["edit_sim"], 100.0)

    def test_completely_different(self):
        res = evaluate_pair("apple orange banana", "table chair window")
        self.assertEqual(res["lcs_len"], 0)
        self.assertEqual(res["lcs_sim"], 0.0)

    def test_one_insertion(self):
        res = evaluate_pair("I like DSA", "I really like DSA")
        self.assertEqual(res["lcs_len"], 3)
        self.assertEqual(res["edit_dist"], 1)

    def test_one_substitution_char(self):
        res = evaluate_pair("cat", "cut", mode="char")
        self.assertEqual(res["edit_dist"], 1)

    def test_one_deletion(self):
        res = evaluate_pair("hello world", "hello")
        self.assertEqual(res["edit_dist"], 1)
        self.assertTrue(0 <= res["lcs_sim"] <= 100)

    def test_different_order(self):
        res = evaluate_pair("A B C D", "D C B A")
        self.assertEqual(res["lcs_len"], 1)

    def test_single_empty_input(self):
        res = evaluate_pair("", "hello")
        self.assertEqual(res["status"], "WARNING_ONE_EMPTY")

    def test_both_empty_inputs(self):
        res = evaluate_pair("", "")
        self.assertEqual(res["status"], "INVALID_BOTH_EMPTY")

    def test_whitespace_and_case_normalization(self):
        res = evaluate_pair("Hello   World", "hello world")
        self.assertEqual(res["lcs_sim"], 100.0)
        self.assertEqual(res["edit_sim"], 100.0)

if __name__ == "__main__":
    unittest.main()
