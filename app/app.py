from pathlib import Path
from collections import defaultdict, deque
import sys

import streamlit as st
import pandas as pd

# ---- Import path setup ----
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (ROOT, SRC):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)
# ----------------------------

from load_data import load_stocks
from sorts import bubble_sort, merge_sort, quick_sort

ALGORITHMS = {
    "Bubble Sort (O(n^2))": bubble_sort,
    "Merge Sort (O(n log n))": merge_sort,
    "QuickSort (O(n log n) avg)": quick_sort,
}

def main():
    st.set_page_config(page_title="Stock Sorting Demo", layout="wide")
    st.title("Sorting Algorithms on Stock Data")

    # ✅ LOAD ONLY merged.csv.csv
    csv_path = ROOT / "data" / "merged.csv.csv"
    st.caption(f"Using merged dataset: {csv_path.name}")

    try:
        df = load_stocks([csv_path])
    except Exception as e:
        st.error(f"Failed to load merged CSV: {e}")
        st.stop()

    # ✅ Validate columns
    needed_cols = ["Company", "Close", "Volume"]
    for col in needed_cols:
        if col not in df.columns:
            st.error(f"Missing required column: {col}")
            st.stop()

    st.write(f"Loaded **{len(df):,}** rows from merged dataset.")

    with st.expander("Preview first 20 rows"):
        st.dataframe(df.head(20), use_container_width=True)

    with st.expander("Companies detected"):
        st.write(f"{df['Company'].nunique()} companies")
        st.dataframe(
            df["Company"].value_counts().rename_axis("Company").reset_index(name="Rows"),
            use_container_width=True,
        )

    # ✅ Controls
    algo_name = st.selectbox("Algorithm", list(ALGORITHMS.keys()))
    attr = st.selectbox("Attribute", ["Close", "Volume", "Company"])
    order = st.selectbox("Order", ["Ascending", "Descending"])
    reverse = order == "Descending"

    n = st.slider("Input size", 100, min(50000, len(df)), min(2000, len(df)), 100)

    companies = sorted(df["Company"].unique())
    selected_company = st.selectbox("Company filter", ["All"] + companies)

    topk = st.slider("Show Top K rows", 10, 200, 50, 10)

    # ✅ apply company filter
    df2 = df if selected_company == "All" else df[df["Company"] == selected_company]
    df2 = df2.head(n)

    # ✅ build sort keys
    if attr == "Company":
        key_vals = df2[attr].astype(str).tolist()
    elif attr == "Volume":
        key_vals = df2[attr].astype(int).tolist()
    else:
        key_vals = df2[attr].astype(float).tolist()

    idxs = list(range(len(df2)))

    algo_fn = ALGORITHMS[algo_name]
    sorted_keys = algo_fn(key_vals, reverse=reverse)

    from collections import defaultdict, deque
    buckets = defaultdict(deque)
    for k, i in zip(key_vals, idxs):
        buckets[k].append(i)

    ordered_indices = []
    for k in sorted_keys:
        if buckets[k]:
            ordered_indices.append(buckets[k].popleft())

    df_sorted = df2.iloc[ordered_indices].head(topk)

    st.subheader("Sorted Preview")
    st.dataframe(df_sorted, use_container_width=True)

if __name__ == "__main__":
    main()
