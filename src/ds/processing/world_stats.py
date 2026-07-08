"""世界の人口・経済統計 (国連 WPP・世界銀行 WDI) の raw -> processed Parquet 変換。"""

import gzip
import zipfile
from pathlib import Path

import polars as pl

from ds.processing.convert import write_parquet

G7_ISO3 = ["CAN", "DEU", "FRA", "GBR", "ITA", "JPN", "USA"]


def process_wpp_population(
    gz_path: str | Path, parquet_path: str | Path, iso3: list[str] = G7_ISO3
) -> Path:
    """国連 WPP の年齢5歳階級・男女別人口 (csv.gz) を指定国に絞って Parquet に変換する。

    原典の人口は千人単位のため人数に換算する。2023年までが実績値、
    2024年以降は中位推計 (variant カラムで判別可能)。
    """
    with gzip.open(gz_path, "rb") as f:
        df = pl.read_csv(f.read(), infer_schema_length=10000)
    df = (
        df.filter(pl.col("ISO3_code").is_in(iso3))
        .select(
            pl.col("ISO3_code").alias("iso3"),
            pl.col("Location").alias("country"),
            pl.col("Variant").alias("variant"),
            pl.col("Time").alias("year"),
            pl.col("AgeGrp").alias("age_group"),
            pl.col("AgeGrpStart").alias("age_start"),
            (pl.col("PopMale") * 1000).round(0).cast(pl.Int64).alias("population_male"),
            (pl.col("PopFemale") * 1000).round(0).cast(pl.Int64).alias("population_female"),
            (pl.col("PopTotal") * 1000).round(0).cast(pl.Int64).alias("population_total"),
        )
        .sort("iso3", "year", "age_start")
    )
    return write_parquet(df, parquet_path)


def process_wdi_indicators(zip_paths: list[str | Path], parquet_path: str | Path) -> Path:
    """世界銀行 WDI の指標別 CSV (zip) を縦持ちに統合して Parquet に変換する。

    zip 内の API_*.csv は先頭4行がメタ情報のため読み飛ばす。値のない国・年の行は除く。
    """
    frames = []
    for zip_path in zip_paths:
        with zipfile.ZipFile(zip_path) as zf:
            name = next(n for n in zf.namelist() if n.startswith("API_"))
            data = zf.read(name)
        df = pl.read_csv(data, skip_rows=4)
        year_cols = [c for c in df.columns if c.strip().isdigit()]
        frames.append(
            df.unpivot(
                on=year_cols,
                index=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
                variable_name="year",
                value_name="value",
            )
        )
    df = (
        pl.concat(frames)
        .rename(
            {
                "Country Name": "country",
                "Country Code": "iso3",
                "Indicator Name": "indicator_name",
                "Indicator Code": "indicator_code",
            }
        )
        .with_columns(
            pl.col("year").cast(pl.Int64),
            pl.col("value").cast(pl.Float64, strict=False),
        )
        .drop_nulls("value")
        .sort("indicator_code", "iso3", "year")
    )
    return write_parquet(df, parquet_path)
