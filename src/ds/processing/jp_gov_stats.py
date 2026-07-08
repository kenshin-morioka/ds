"""日本の公的統計 (e-Stat) の raw CSV -> processed Parquet 変換。"""

import csv
import io
from pathlib import Path

import polars as pl

CENSUS_COLUMNS = {
    "都道府県コード": "pref_code",
    "都道府県名": "pref_name",
    "元号": "era",
    "和暦（年）": "era_year",
    "西暦（年）": "year",
    "注": "note",
    "人口（総数）": "population_total",
    "人口（男）": "population_male",
    "人口（女）": "population_female",
}


def _read_cp932(path: str | Path) -> str:
    """e-Stat の CSV は Shift_JIS (cp932) なので UTF-8 文字列に変換して返す。"""
    return Path(path).read_bytes().decode("cp932")


def _write_parquet(df: pl.DataFrame, parquet_path: str | Path) -> Path:
    parquet_path = Path(parquet_path)
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    df.write_parquet(parquet_path)
    return parquet_path


def process_census_population(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """国勢調査 男女別人口 (全国・都道府県) の CSV を Parquet に変換する。

    末尾の注記行 (列数が揃わない行) を除去し、カラム名を英語スネークケースへ変換する。
    人口の非調査値 (「-」) は null にする。
    """
    header, *rows = csv.reader(io.StringIO(_read_cp932(csv_path)))
    body = [row for row in rows if len(row) == len(header)]
    df = (
        pl.DataFrame(body, schema=header, orient="row")
        .rename(CENSUS_COLUMNS)
        .with_columns(
            pl.col("era_year", "year").cast(pl.Int64),
            pl.col("population_total", "population_male", "population_female").cast(
                pl.Int64, strict=False
            ),
        )
    )
    return _write_parquet(df, parquet_path)


def process_cpi_annual(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """消費者物価指数 (2020年基準・全国・年平均・中分類) の CSV を Parquet に変換する。

    1行目の日本語ヘッダーを採用し、2〜6行目 (英語名・品目符号・連番・ウエイト) を
    スキップする。指数値のうち数値化できないもの (未調査期間の「…」等) は null にする。
    """
    df = pl.read_csv(io.StringIO(_read_cp932(csv_path)), skip_rows_after_header=5)
    return _write_parquet(
        df.rename({df.columns[0]: "year"}).with_columns(
            pl.col("year").cast(pl.Utf8).str.strip_chars().cast(pl.Int64),
            pl.exclude("year").cast(pl.Float64, strict=False),
        ),
        parquet_path,
    )
