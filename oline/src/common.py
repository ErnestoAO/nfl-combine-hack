"""Shared helpers for the O-line project.

Data paths come from scripts/paths.py (BDB_DATA / BDB_INTERIM env vars work as in the rest of the repo).
Caches go to data/interim/oline/; small result tables go to oline/results/ (aggregates only, no names).
"""
import sys, pathlib
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import savgol_filter

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from paths import raw, interim  # noqa: E402

CACHE = lambda name: interim(name, "oline")          # data/interim/oline/<name>
RESULTS = ROOT / "oline" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
DT = 0.1                                             # 10 Hz
SEASONS = (2023, 2024, 2025)


def csv(name):
    """DuckDB read_csv expression for a Kaggle file, with NA as null."""
    extra = ", types={'event_id':'VARCHAR'}" if name == "combine_tracking.csv" else ""
    return f"read_csv('{raw(name)}', nullstr='NA', sample_size=-1{extra})"


# ---------------------------------------------------------------- kinematics
def sg_kinematics(df, group_cols, w=7):
    """Add vx, vy, v, ax, ay from x,y with a Savitzky-Golay filter (poly 2), per group.
    Same filter for Combine and game data (vendor s/a columns are built differently in the two files)."""
    df = df.sort_values(group_cols + ["time"]).reset_index(drop=True)
    out = {k: np.full(len(df), np.nan) for k in ("vx", "vy", "ax", "ay")}
    for _, idx in df.groupby(group_cols, sort=False).indices.items():
        if len(idx) < w:
            continue
        x, y = df.x.values[idx], df.y.values[idx]
        out["vx"][idx] = savgol_filter(x, w, 2, deriv=1, delta=DT)
        out["vy"][idx] = savgol_filter(y, w, 2, deriv=1, delta=DT)
        out["ax"][idx] = savgol_filter(x, w, 2, deriv=2, delta=DT)
        out["ay"][idx] = savgol_filter(y, w, 2, deriv=2, delta=DT)
    for k, v in out.items():
        df[k] = v
    df["v"] = np.hypot(df.vx, df.vy)
    return df


# ---------------------------------------------------------------- statistics
def within(df, col, by="pos"):
    """Demean a column within groups (e.g., T / G / C)."""
    return df[col] - df.groupby(by)[col].transform("mean")


def partial_spearman(x, y, Z=None):
    """Spearman correlation of x and y after removing linear effects of Z on the ranks."""
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    if Z is not None and np.size(Z):
        Z = np.column_stack([np.ones(len(rx)), np.column_stack([stats.rankdata(z) for z in np.atleast_2d(np.asarray(Z).T)])])
        rx = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
        ry = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    return np.corrcoef(rx, ry)[0, 1]


def boot_ci(fn, n, B=2000, seed=0):
    """Percentile bootstrap CI over players (rows). fn(idx) -> statistic."""
    rng = np.random.default_rng(seed)
    vals = [fn(rng.integers(0, n, n)) for _ in range(B)]
    return np.nanpercentile(vals, [2.5, 97.5])


def bh(p):
    """Benjamini-Hochberg adjusted p-values."""
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty_like(q)
    out[o] = np.minimum(q, 1)
    return out


def spearman_brown(r):
    return 2 * r / (1 + r)


def save(df, name):
    """Write an aggregate result table to oline/results/ and print it."""
    path = RESULTS / name
    df.to_csv(path, index=False)
    print(f"\n== {name}\n{df.to_string(index=False)}")
    return path
