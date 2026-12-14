# Smart Text Similarity and Plagiarism Detection System

Pairwise text-similarity and copied-passage identification using **Dynamic Programming** — Longest Common Subsequence (LCS) and Levenshtein Edit Distance.

> **Scope note:** This tool compares **Document A with Document B** (or pasted text A with pasted text B). It detects textual overlap and similarity; it does **not** prove who copied from whom, and it does **not** search the web or external databases. A similarity percentage is an indicator for **human review**, not a final plagiarism verdict.

---

## Project Info

- **Course:** Design and Analysis of Algorithms (DSA)
- **Type:** Group project (4 members)
- **Language:** Python
- **Interface:** Streamlit
- **Core algorithms:** LCS (Dynamic Programming), Levenshtein Edit Distance (Dynamic Programming)

---

## Features

- Upload two `.txt` documents or paste text into two input areas
- Consistent preprocessing (case, whitespace, punctuation — configurable)
- **LCS:** computes LCS length, reconstructs one common subsequence, Dice-style similarity %
- **Edit Distance:** computes minimum insertions/deletions/substitutions, normalized similarity %
- Side-by-side matched/difference view
- Benchmarking: execution time (`time.perf_counter`) and memory (`tracemalloc`) across input sizes
- Performance graphs (Matplotlib)

---

## Algorithms & Formulas

### Longest Common Subsequence (LCS)
- Recurrence:
  - If `A[i-1] == B[j-1]`: `dp[i][j] = 1 + dp[i-1][j-1]`
  - Else: `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`
- Time: **O(m×n)** | Space: **O(m×n)** full table (O(min(m,n)) two-row for length only)
- Similarity: `2 × LCS_length / (m + n) × 100`

### Levenshtein Edit Distance
- Recurrence:
  - `dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + cost)`
- Time: **O(m×n)** | Space: **O(m×n)**
- Similarity: `(1 − distance / max(m,n)) × 100`

> The two scores measure similarity differently and are **not expected to be identical**. Both are reported separately. Scores are labelled **"text similarity score"**, never "X% plagiarised".

---

## Repository Structure
