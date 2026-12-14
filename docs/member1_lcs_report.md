# LCS Section — Member 1

## 1. Theory
A subsequence preserves the relative order of elements but need not be
contiguous. Example: LCS of "ABCDEF" and "AEBDF" is "ABDF" (length 4).

## 2. Recurrence
Let A have length m and B have length n.
dp[i][j] = LCS length of A[:i] and B[:j].

Base cases:
    dp[i][0] = 0
    dp[0][j] = 0

Recurrence:
    if A[i-1] == B[j-1]:  dp[i][j] = 1 + dp[i-1][j-1]
    else:                 dp[i][j] = max(dp[i-1][j], dp[i][j-1])

## 3. Pseudocode
    for i in 1..m:
        for j in 1..n:
            if A[i-1] == B[j-1]:
                dp[i][j] = 1 + dp[i-1][j-1]
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    backtrack from dp[m][n] to reconstruct one LCS.

## 4. Complexity
Time:  O(m * n)
Space: O(m * n) for full table (required for reconstruction)
       O(min(m, n)) two-row optimization for length-only
       (demonstrated in lcs_length_two_row)

## 5. Similarity formula
LCS similarity (%) = 2 * LCS_length / (m + n) * 100
Dice-style normalization, in [0, 100].
For two empty inputs, return 0.0 (documented convention).

## 6. Sample dry run (ABCDEF vs AEBDF)
[Paste the filled DP table here — see instructions below]

## 7. Subsequence vs substring
Subsequence: order preserved, gaps allowed.
Substring:   contiguous.
LCS finds subsequences, NOT contiguous copied paragraphs.
We label output "common subsequence", never "copied passage".

## 8. Implementation notes
- Character mode and token mode both supported (generic sequences).
- One LCS is returned; LCS may not be unique.
- Reconstruction requires the full table; two-row version is length-only.