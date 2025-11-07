import os
from pathlib import Path
import pandas as pd

def _read_csv_safe(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV not found: {path}")

    try:
        return pd.read_csv(path)
    except:
        pass

    try:
        return pd.read_csv(path, engine="python")
    except:
        pass

    try:
        return pd.read_csv(path, sep=";")
    except:
        pass

    try:
        return pd.read_csv(path, sep="\t")
    except:
        pass

    try:
        return pd.read_csv(path, sep="|")
    except:
        pass

    raise ValueError(f"Unable to read CSV: {path}")

def _strip_headers(df):
    return df.rename(columns={c: c.strip() for c in df.columns})

def _lower_map(df):
    return {c.lower(): c for c in df.columns}

def _standardize_company(df, path):
    df = _strip_headers(df)
    lower = _lower_map(df)

    for alias in ["company","ticker","symbol","security","name"]:
        if alias in lower:
            df["Company"] = df[lower[alias]].astype(str).str.upper().str.strip()
            return df

    token = Path(path).stem.split("_")[0].upper()
    df["Company"] = token
    return df

def _standardize_ohlcv(df):
    df = _strip_headers(df)
    lower = _lower_map(df)

    def rename(alias, canonical):
        nonlocal df, lower
        if alias in lower and canonical not in df.columns:
            df = df.rename(columns={lower[alias]: canonical})
            lower = _lower_map(df)

    for alias in ["date","timestamp","time"]:
        rename(alias, "Date")

    for alias in ["open","open price","opening price"]:
        rename(alias, "Open")

    for alias in ["high","high price"]:
        rename(alias, "High")

    for alias in ["low","low price"]:
        rename(alias, "Low")

    for alias in ["close","adj close","closing price","price"]:
        rename(alias, "Close")

    for alias in ["volume","total volume","shares traded"]:
        rename(alias, "Volume")

    keep = [c for c in ["Date","Open","High","Low","Close","Volume","Company"] if c in df.columns]
    df = df[keep].copy()

    if "Date" in df:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    for col in ["Open","High","Low","Close","Volume"]:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

def load_stocks(paths):
    frames = []

    for p in paths:
        raw = _read_csv_safe(str(p))
        raw = _standardize_company(raw, p)
        std = _standardize_ohlcv(raw)
        frames.append(std)

    df = pd.concat(frames, ignore_index=True)

    need = [c for c in ["Date","Close","Volume"] if c in df.columns]
    if need:
        df = df.dropna(subset=need)

    if "Date" in df:
        df = df.sort_values("Date")

    return df.reset_index(drop=True)
