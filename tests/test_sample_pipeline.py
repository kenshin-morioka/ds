"""サンプルデータの 取得 -> 変換 -> 集計 パイプラインのテスト。"""

import polars as pl

from ds.analysis.aggregate import query_parquet
from ds.ingestion.loaders import load_csv, load_parquet
from ds.processing.convert import csv_to_parquet
from ds.utils.paths import RAW_DIR

SAMPLE_CSV = RAW_DIR / "sample" / "tokyo_weather_2023.csv"


def test_load_csv():
    df = load_csv(SAMPLE_CSV)
    assert df.shape == (12, 4)
    assert set(df.columns) == {"date", "city", "avg_temp_c", "precipitation_mm"}
    assert df["date"].dtype == pl.Date


def test_csv_to_parquet_roundtrip(tmp_path):
    parquet_path = csv_to_parquet(SAMPLE_CSV, tmp_path / "out" / "weather.parquet")
    assert parquet_path.exists()
    df = load_parquet(parquet_path)
    assert df.shape == (12, 4)


def test_duckdb_aggregation(tmp_path):
    parquet_path = csv_to_parquet(SAMPLE_CSV, tmp_path / "weather.parquet")
    result = query_parquet(
        parquet_path,
        "SELECT count(*) AS n, round(avg(avg_temp_c), 1) AS avg_temp FROM dataset",
    )
    assert result["n"][0] == 12
    assert 15.0 < result["avg_temp"][0] < 20.0
