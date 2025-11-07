from typing import Tuple, Iterable, Union
from pathlib import Path
import pandas as pd

try:
    from .load_data import load_stocks
except ImportError:
    from load_data import load_stocks

def build_arrays(paths):
    df = load_stocks(paths)

    closes = df["Close"].astype(float).tolist()
    volumes = df["Volume"].astype(int).tolist()
    companies = df["Company"].astype(str).tolist()

    return df, closes, volumes, companies

if __name__ == "__main__":
    merged = Path("data") / "merged.csv.csv"
    df, closes, volumes, companies = build_arrays([merged])

    print("Rows:", len(df))
    print("Closes:", len(closes))
    print("Volumes:", len(volumes))
    print("Companies:", len(companies))
