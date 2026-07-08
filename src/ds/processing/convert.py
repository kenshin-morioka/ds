"""データ形式の変換。raw (CSV) -> processed (Parquet) を担う。"""

from pathlib import Path

import polars as pl


def csv_to_parquet(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """CSV を読み込み Parquet として保存する。出力先ディレクトリは自動作成する。"""
    parquet_path = Path(parquet_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    pl.read_csv(csv_path, try_parse_dates=True).write_parquet(parquet_path)
    return parquet_path
