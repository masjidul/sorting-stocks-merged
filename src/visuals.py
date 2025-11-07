import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def plot_curves(csv_path, out_dir):
    df = pd.read_csv(csv_path)

    med = df.groupby(["attribute","algo","n"])["seconds"].median().reset_index()

    for attr in med["attribute"].unique():
        sub = med[med["attribute"] == attr]

        plt.figure()

        for algo in sub["algo"].unique():
            cur = sub[sub["algo"] == algo].sort_values("n")
            plt.plot(cur["n"], cur["seconds"], marker="o", label=algo)

        plt.title(f"Sorting Performance on {attr}")
        plt.xlabel("Input Size (n)")
        plt.ylabel("Median Time (s)")
        plt.legend()
        plt.tight_layout()

        out_path = Path(out_dir) / f"perf_{attr.lower()}.png"
        plt.savefig(out_path, dpi=150)
        plt.close()

if __name__ == "__main__":
    BASE = Path(__file__).resolve().parents[1]

    csv_path = BASE / "results" / "tables" / "sort_benchmarks.csv"
    out_dir  = BASE / "results" / "figures"

    plot_curves(csv_path, out_dir)
    print("Saved figures to:", out_dir)
