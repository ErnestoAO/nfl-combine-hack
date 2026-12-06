"""Shared data locations for every script in this repo.

RAW      Kaggle CSVs. Default: <repo>/nfl-big-data-bowl-2027/  (override with BDB_DATA=/path)
INTERIM  Parquet caches and intermediate outputs. Default: <repo>/data/interim/  (override with BDB_INTERIM=/path)

Scripts add this folder to sys.path and import from here, so they run from any working directory.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("BDB_DATA", ROOT / "nfl-big-data-bowl-2027")).expanduser().resolve()
INTERIM = Path(os.environ.get("BDB_INTERIM", ROOT / "data" / "interim")).expanduser().resolve()
INTERIM.mkdir(parents=True, exist_ok=True)


def raw(name: str) -> str:
    """Absolute path (str) to a Kaggle CSV, with a clear error if it is missing."""
    p = RAW / name
    if not p.exists():
        raise FileNotFoundError(f"{p} not found. Put the Kaggle CSVs in {RAW} or set BDB_DATA.")
    return p.as_posix()


def interim(name: str, sub: str = "") -> str:
    """Absolute path (str) inside INTERIM (optionally in a subfolder, created on demand)."""
    d = INTERIM / sub if sub else INTERIM
    d.mkdir(parents=True, exist_ok=True)
    return (d / name).as_posix()
