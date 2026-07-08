"""生データの読み込み。"""

from pathlib import Path

import polars as pl


def load_csv(path: str | Path) -> pl.DataFrame:
    """CSV を Polars DataFrame として読み込む。"""
    return pl.read_csv(path, try_parse_dates=True)


def load_parquet(path: str | Path) -> pl.DataFrame:
    """Parquet を Polars DataFrame として読み込む。"""
    return pl.read_parquet(path)
