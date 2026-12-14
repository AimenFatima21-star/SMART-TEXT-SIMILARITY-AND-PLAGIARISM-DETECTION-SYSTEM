"""
lcs.py
Longest Common Subsequence (LCS) using Dynamic Programming.
Owner: Member 1 (Algorithm Lead - LCS)

Supports both character-level and token-level sequences.
All functions accept generic sequences (strings or lists) so the same code
works for characters OR tokens.

Complexity:
    Time:  O(m * n)
    Space: O(m * n) for full table (needed for reconstruction)
"""


def lcs_length(a, b):
    """
    Return the length of the Longest Common Subsequence of sequences a and b.

    Args:
        a: first sequence (str or list)
        b: second sequence (str or list)

    Returns:
        int: LCS length
    """
    m, n = len(a), len(b)
    if m == 0 or n == 0:
        return 0

    # dp[i][j] = LCS length of a[:i] and b[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = 1 + dp[i - 1][j - 1]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    return dp[m][n]


def lcs_length_two_row(a, b):
    """
    Memory-optimized LCS length using only two rows: O(min(m,n)) space.
    NOTE: This returns LENGTH ONLY. It cannot reconstruct the subsequence.
    Included to demonstrate the space/time tradeoff for the report/viva.

    Args:
        a: first sequence
        b: second sequence

    Returns:
        int: LCS length
    """
    m, n = len(a), len(b)
    if m == 0 or n == 0:
        return 0

    # Ensure b is the shorter sequence for memory efficiency
    if n > m:
        a, b = b, a
        m, n = n, m

    prev = [0] * (n + 1)
    curr = [0] * (n + 1)

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                curr[j] = 1 + prev[j - 1]
            else:
                curr[j] = max(prev[j], curr[j - 1])
        prev, curr = curr, [0] * (n + 1)

    return prev[n]


def lcs_reconstruct(a, b):
    """
    Return ONE Longest Common Subsequence of a and b as a list.

    NOTE: LCS is not unique. This returns one valid LCS.
    The result is a subsequence — it may skip elements and is NOT
    necessarily a contiguous copied passage.

    Args:
        a: first sequence
        b: second sequence

    Returns:
        list: one LCS (list of characters or tokens)
    """
    m, n = len(a), len(b)
    if m == 0 or n == 0:
        return []

    # Build full DP table
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = 1 + dp[i - 1][j - 1]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    # Backtrack from dp[m][n] to reconstruct one LCS
    result = []
    i, j = m, n
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            result.append(a[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1

    result.reverse()
    return result


def lcs_similarity(a, b):
    """
    Dice-style LCS similarity percentage.

    Formula: 2 * LCS_length / (m + n) * 100
    Returns a value in [0, 100].

    For two empty inputs, returns 0.0 (documented convention; no division by zero).

    Args:
        a: first sequence
        b: second sequence

    Returns:
        float: similarity percentage (0.0 – 100.0)
    """
    m, n = len(a), len(b)
    if m + n == 0:
        return 0.0  # documented convention for two empty inputs
    length = lcs_length(a, b)
    return (2.0 * length / (m + n)) * 100.0


def lcs_full_analysis(a, b):
    """
    Convenience wrapper used by the UI / benchmark layer.

    Returns a dict with:
        length, subsequence, similarity, m, n, dp_cells
    """
    m, n = len(a), len(b)
    length = lcs_length(a, b)
    subseq = lcs_reconstruct(a, b)
    sim = lcs_similarity(a, b)
    return {
        "algorithm": "LCS",
        "length": length,
        "subsequence": subseq,
        "similarity": round(sim, 2),
        "m": m,
        "n": n,
        "dp_cells": m * n,
    }


# ------------------------- Quick self-test -------------------------
if __name__ == "__main__":
    # Classic example from the plan
    a = "ABCDEF"
    b = "AEBDF"
    print("A =", a)
    print("B =", b)
    print("LCS length:", lcs_length(a, b))          # 4
    print("LCS subsequence:", "".join(lcs_reconstruct(a, b)))  # ABDF
    print("LCS similarity %:", round(lcs_similarity(a, b), 2))
    print("Two-row length (must match):", lcs_length_two_row(a, b))
    print()

    # Identical
    a = "data structures are important"
    print("Identical sim %:", lcs_similarity(a, a))   # 100.0

    # Completely different
    print("Different sim %:",
          round(lcs_similarity("apple orange banana", "table chair window"), 2))

    # Empty
    print("Empty vs text:", lcs_similarity("", "hello"))
    print("Both empty:", lcs_similarity("", ""))