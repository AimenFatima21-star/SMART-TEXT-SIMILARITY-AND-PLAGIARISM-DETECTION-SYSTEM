import os
import time
import tracemalloc
import statistics
import csv
import matplotlib.pyplot as plt

# Note: Once Member 1 (lcs.py) and Member 2 (edit_distance.py) push their files,
# replace these two functions with:
# from lcs import compute_lcs_length
# from edit_distance import compute_edit_distance

def compute_lcs_length(seq_a, seq_b):
    """Standard O(m*n) Dynamic Programming implementation for LCS length."""
    m, n = len(seq_a), len(seq_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if seq_a[i - 1] == seq_b[j - 1]:
                dp[i][j] = 1 + dp[i - 1][j - 1]
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]

def compute_edit_distance(seq_a, seq_b):
    """Standard O(m*n) Dynamic Programming implementation for Levenshtein Distance."""
    m, n = len(seq_a), len(seq_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if seq_a[i - 1] == seq_b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    return dp[m][n]

def calculate_lcs_similarity(lcs_len, m, n):
    return (2 * lcs_len / (m + n)) * 100 if (m + n) > 0 else 0.0

def calculate_edit_similarity(distance, m, n):
    max_len = max(m, n)
    return (1 - (distance / max_len)) * 100 if max_len > 0 else 0.0

def measure_algorithm(func, seq_a, seq_b, runs=5):
    """Measures median execution time (ms) and peak traced memory (KB)."""
    times_ms, peak_memories_kb = [], []
    result = None
    for _ in range(runs):
        tracemalloc.start()
        start_time = time.perf_counter()
        result = func(seq_a, seq_b)
        end_time = time.perf_counter()
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        times_ms.append((end_time - start_time) * 1000)
        peak_memories_kb.append(peak_bytes / 1024)
    return {
        "result": result,
        "median_time_ms": round(statistics.median(times_ms), 4),
        "peak_memory_kb": round(statistics.median(peak_memories_kb), 2)
    }

def run_benchmarks():
    os.makedirs("results/performance_graphs", exist_ok=True)
    dataset_names = ["1_Tiny", "2_Small", "3_Medium", "4_Large", "5_Unequal"]
    records = []

    for name in dataset_names:
        with open(f"sample_documents/{name}_A.txt", "r", encoding="utf-8") as f:
            tokens_a = f.read().split()
        with open(f"sample_documents/{name}_B.txt", "r", encoding="utf-8") as f:
            tokens_b = f.read().split()

        m, n = len(tokens_a), len(tokens_b)
        lcs_m = measure_algorithm(compute_lcs_length, tokens_a, tokens_b)
        ed_m = measure_algorithm(compute_edit_distance, tokens_a, tokens_b)

        records.append({
            "Test_Case": name,
            "m_Tokens_A": m,
            "n_Tokens_B": n,
            "DP_Cells_m_x_n": m * n,
            "LCS_Length": lcs_m["result"],
            "LCS_Similarity_%": round(calculate_lcs_similarity(lcs_m["result"], m, n), 2),
            "LCS_Median_Time_ms": lcs_m["median_time_ms"],
            "LCS_Peak_Memory_KB": lcs_m["peak_memory_kb"],
            "Edit_Distance": ed_m["result"],
            "Edit_Similarity_%": round(calculate_edit_similarity(ed_m["result"], m, n), 2),
            "Edit_Median_Time_ms": ed_m["median_time_ms"],
            "Edit_Peak_Memory_KB": ed_m["peak_memory_kb"]
        })

    csv_path = "results/benchmark_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    print(f"Saved benchmarks to {csv_path}")

if __name__ == "__main__":
    run_benchmarks()
