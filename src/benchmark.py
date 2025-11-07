import time
import statistics as stats
import csv
from pathlib import Path

try:
    from .preprocess import build_arrays
    from .sorts import bubble_sort, merge_sort, quick_sort
except ImportError:
    from preprocess import build_arrays
    from sorts import bubble_sort, merge_sort, quick_sort

ALGORITHMS = {
    "bubble": bubble_sort,
    "merge": merge_sort,
    "quick": quick_sort,
}

def _time_once(func, data, reverse=False):
    import time
    start = time.perf_counter()
    func(data, reverse=reverse)
    return time.perf_counter() - start

def median_time(func, data, repeats=5, reverse=False):
    import statistics as stats
    return stats.median([_time_once(func, data, reverse) for _ in range(repeats)])

def run_benchmarks(csv_file, sizes, out_csv):
    df, closes, vols, comps = build_arrays([csv_file])

    datasets = [
        ("Close", closes, False),
        ("Volume", vols, False),
        ("Company", comps, False),
    ]

    rows = []

    for attr_name, data, reverse in datasets:
        for n in sizes:
            subset = data[:n]

            for algo_name, algo_fn in ALGORITHMS.items():

                if algo_name == "bubble" and n > 10000:
                    continue

                t = median_time(algo_fn, subset, repeats=5, reverse=reverse)

                print(f"{algo_name:6} | {attr_name:7} | n={n:6} | {t:.6f}s")

                rows.append({
                    "algo": algo_name,
                    "attribute": attr_name,
                    "n": n,
                    "repeats": 5,
                    "seconds": t
                })

    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["algo","attribute","n","repeats","seconds"])
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    BASE = Path(__file__).resolve().parents[1]
    csv_file = BASE / "data" / "merged.csv.csv"

    out_csv = BASE / "results" / "tables" / "sort_benchmarks.csv"
    sizes = [1000, 2500, 5000, 10000, 20000]

    run_benchmarks(csv_file, sizes, out_csv)
    print("Benchmark complete:", out_csv)
