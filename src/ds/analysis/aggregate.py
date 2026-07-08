"""DuckDB を使った SQL 集計。"""

from pathlib import Path

import duckdb
import polars as pl


def query_parquet(parquet_path: str | Path, sql: str) -> pl.DataFrame:
    """Parquet ファイルに対して SQL を実行し Polars DataFrame で返す。

    SQL 内ではテーブル名 `dataset` で対象 Parquet を参照できる。
    """
    with duckdb.connect() as con:
        con.read_parquet(str(parquet_path)).create_view("dataset")
        return con.execute(sql).pl()
