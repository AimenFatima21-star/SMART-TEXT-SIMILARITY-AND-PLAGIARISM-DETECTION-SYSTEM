"""
edit_distance.py
================
Levenshtein Edit Distance using Dynamic Programming.
Owner: Member 2 (Algorithm lead: Edit Distance)

Every function works on any *sequence*:
  - a string  -> character-level comparison   e.g. "kitten"
  - a list    -> token-level comparison       e.g. ["i", "like", "dsa"]
So preprocessing.py (Member 3) decides the unit; this module does not
clean or split text itself. Both algorithms must receive the SAME
preprocessed input for a fair comparison.

Definitions
-----------
dp[i][j] = minimum number of insertions, deletions and substitutions
           needed to turn the first i elements of A into the first j
           elements of B.

Base cases:  dp[i][0] = i   (delete all i elements)
             dp[0][j] = j   (insert all j elements)

Recurrence:  cost = 0 if A[i-1] == B[j-1] else 1
             dp[i][j] = min( dp[i-1][j]   + 1,      # deletion
                             dp[i][j-1]   + 1,      # insertion
                             dp[i-1][j-1] + cost )  # match / substitution

Complexity:  Time  O(m x n)
             Space O(m x n) full table, O(min(m, n)) with two rows
             (two-row version gives the distance only, no operations).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence

# Operation names used in the output (agreed with Member 1 / Member 3)
MATCH = "match"
SUBSTITUTE = "substitute"
INSERT = "insert"
DELETE = "delete"


# ----------------------------------------------------------------------
# 1. Full DP table
# ----------------------------------------------------------------------
def edit_distance_table(a: Sequence, b: Sequence) -> List[List[int]]:
    """Build and return the full (m+1) x (n+1) DP table."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):          # base case: column 0
        dp[i][0] = i
    for j in range(n + 1):          # base case: row 0
        dp[0][j] = j

    for i in range(1, m + 1):
        ai = a[i - 1]
        row, prev = dp[i], dp[i - 1]
        for j in range(1, n + 1):
            cost = 0 if ai == b[j - 1] else 1
            row[j] = min(
                prev[j] + 1,            # deletion
                row[j - 1] + 1,         # insertion
                prev[j - 1] + cost,     # match / substitution
            )
    return dp


def edit_distance(a: Sequence, b: Sequence) -> int:
    """Levenshtein distance using the full table. O(m*n) time and space."""
    return edit_distance_table(a, b)[len(a)][len(b)]


# ----------------------------------------------------------------------
# 2. Space-optimised version (distance only)
# ----------------------------------------------------------------------
def edit_distance_optimized(a: Sequence, b: Sequence) -> int:
    """
    Same result as edit_distance(), but keeps only two rows.
    Time O(m*n), space O(min(m, n)).
    Cannot reconstruct operations because the full table is discarded.
    """
    if len(a) < len(b):             # make b the shorter sequence
        a, b = b, a                 # (distance is symmetric, so this is safe)
    n = len(b)

    prev = list(range(n + 1))       # row 0
    for i in range(1, len(a) + 1):
        curr = [i] + [0] * n        # dp[i][0] = i
        ai = a[i - 1]
        for j in range(1, n + 1):
            cost = 0 if ai == b[j - 1] else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[n]


# ----------------------------------------------------------------------
# 3. Reconstruct the edit operations (backtracking)
# ----------------------------------------------------------------------
@dataclass
class EditOp:
    op: str                 # match / substitute / insert / delete
    a_item: Optional[object]  # element from A (None for insert)
    b_item: Optional[object]  # element from B (None for delete)
    a_index: Optional[int]    # 0-based position in A (None for insert)
    b_index: Optional[int]    # 0-based position in B (None for delete)

    def describe(self) -> str:
        if self.op == MATCH:
            return f"keep      {self.a_item!r}"
        if self.op == SUBSTITUTE:
            return f"replace   {self.a_item!r} -> {self.b_item!r}"
        if self.op == DELETE:
            return f"delete    {self.a_item!r}"
        return f"insert    {self.b_item!r}"


def edit_operations(a: Sequence, b: Sequence,
                    table: Optional[List[List[int]]] = None) -> List[EditOp]:
    """
    Backtrack from dp[m][n] to dp[0][0] and return one optimal list of
    operations that turns A into B, in left-to-right order.
    When several optimal paths exist, preference is:
    match/substitute (diagonal) > delete (up) > insert (left).
    """
    dp = table if table is not None else edit_distance_table(a, b)
    i, j = len(a), len(b)
    ops: List[EditOp] = []

    while i > 0 or j > 0:
        if i > 0 and j > 0:
            same = a[i - 1] == b[j - 1]
            if dp[i][j] == dp[i - 1][j - 1] + (0 if same else 1):
                ops.append(EditOp(MATCH if same else SUBSTITUTE,
                                  a[i - 1], b[j - 1], i - 1, j - 1))
                i, j = i - 1, j - 1
                continue
        if i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(EditOp(DELETE, a[i - 1], None, i - 1, None))
            i -= 1
        else:
            ops.append(EditOp(INSERT, None, b[j - 1], None, j - 1))
            j -= 1

    ops.reverse()
    return ops


def apply_operations(a: Sequence, ops: List[EditOp]) -> list:
    """Apply operations to A and return the result as a list (used in tests)."""
    out = []
    for op in ops:
        if op.op in (MATCH, SUBSTITUTE, INSERT):
            out.append(op.b_item)
        # DELETE adds nothing
    return out


# ----------------------------------------------------------------------
# 4. Similarity percentage
# ----------------------------------------------------------------------
def edit_similarity(a: Sequence, b: Sequence,
                    distance: Optional[int] = None) -> Optional[float]:
    """
    Edit similarity (%) = (1 - distance / max(m, n)) * 100
    Returns None when both inputs are empty (documented 'Not applicable'
    convention - avoids division by zero). Result is always in 0..100.
    """
    longest = max(len(a), len(b))
    if longest == 0:
        return None
    d = edit_distance_optimized(a, b) if distance is None else distance
    return (1 - d / longest) * 100


# ----------------------------------------------------------------------
# 5. One call that returns everything the interface needs
# ----------------------------------------------------------------------
@dataclass
class EditDistanceResult:
    distance: int
    similarity: Optional[float]
    m: int
    n: int
    operations: List[EditOp] = field(default_factory=list)
    matches: int = 0
    substitutions: int = 0
    insertions: int = 0
    deletions: int = 0


def analyze(a: Sequence, b: Sequence,
            with_operations: bool = True) -> EditDistanceResult:
    """
    Main entry point for app.py / benchmark.py.
    with_operations=False uses the two-row version (less memory, no ops).
    """
    if with_operations:
        table = edit_distance_table(a, b)
        dist = table[len(a)][len(b)]
        ops = edit_operations(a, b, table)
    else:
        dist = edit_distance_optimized(a, b)
        ops = []

    res = EditDistanceResult(dist, edit_similarity(a, b, dist),
                             len(a), len(b), ops)
    for op in ops:
        if op.op == MATCH:
            res.matches += 1
        elif op.op == SUBSTITUTE:
            res.substitutions += 1
        elif op.op == INSERT:
            res.insertions += 1
        else:
            res.deletions += 1
    return res


# ----------------------------------------------------------------------
# Helper for the report / viva: print a DP table
# ----------------------------------------------------------------------
def format_table(a: Sequence, b: Sequence) -> str:
    dp = edit_distance_table(a, b)
    lab = lambda x: str(x)[:6]
    w = max(3, *(len(lab(x)) for x in list(a) + list(b))) + 1 if (a or b) else 4
    lines = [" " * (w * 2) + "".join(f"{lab(x):>{w}}" for x in b)]
    for i in range(len(a) + 1):
        head = f"{'':>{w}}" if i == 0 else f"{lab(a[i-1]):>{w}}"
        lines.append(head + "".join(f"{v:>{w}}" for v in dp[i]))
    return "\n".join(lines)


if __name__ == "__main__":
    A, B = "kitten", "sitting"
    print(f"Character level: {A!r} -> {B!r}\n")
    print(format_table(A, B), "\n")
    r = analyze(A, B)
    for op in r.operations:
        print("  ", op.describe())
    print(f"\nDistance = {r.distance}, similarity = {r.similarity:.2f}%")

    A2 = "i like dsa".split()
    B2 = "i really like dsa".split()
    r2 = analyze(A2, B2)
    print(f"\nToken level: {A2} -> {B2}")
    for op in r2.operations:
        print("  ", op.describe())
    print(f"Distance = {r2.distance}, similarity = {r2.similarity:.2f}%")
