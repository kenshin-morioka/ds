"""日本の公的統計 (e-Stat) の raw CSV -> processed Parquet 変換。"""

import csv
import io
from pathlib import Path

import polars as pl

from ds.processing.convert import write_parquet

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

CENSUS_AGE_SEX_COLUMNS = {
    "元号": "era",
    "和暦（年）": "era_year",
    "西暦（年）": "year",
    "年齢5歳階級": "age_group",
    "人口（総数）": "population_total",
    "人口（男）": "population_male",
    "人口（女）": "population_female",
}


def _read_cp932(path: str | Path) -> str:
    """e-Stat の CSV は Shift_JIS (cp932) なので UTF-8 文字列に変換して返す。"""
    return Path(path).read_bytes().decode("cp932")


def _estat_table(csv_path: str | Path) -> pl.DataFrame:
    """e-Stat CSV を読み、列数の揃わない注記行を除いた文字列 DataFrame を返す。"""
    header, *rows = csv.reader(io.StringIO(_read_cp932(csv_path)))
    body = [row for row in rows if len(row) == len(header)]
    return pl.DataFrame(body, schema=header, orient="row")


def process_census_population(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """国勢調査 男女別人口 (全国・都道府県) の CSV を Parquet に変換する。

    カラム名を英語スネークケースへ変換し、人口の非調査値 (「-」) は null にする。
    """
    df = _estat_table(csv_path).rename(CENSUS_COLUMNS).with_columns(
        pl.col("era_year", "year").cast(pl.Int64),
        pl.col("population_total", "population_male", "population_female").cast(
            pl.Int64, strict=False
        ),
    )
    return write_parquet(df, parquet_path)


def process_census_age_sex(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """国勢調査 年齢5歳階級・男女別人口 (全国) の CSV を Parquet に変換する。

    age_group には各年齢階級のほか「総数」行も含まれる。
    """
    df = _estat_table(csv_path).rename(CENSUS_AGE_SEX_COLUMNS).with_columns(
        pl.col("era_year", "year").cast(pl.Int64),
        pl.col("population_total", "population_male", "population_female").cast(
            pl.Int64, strict=False
        ),
    )
    return write_parquet(df, parquet_path)


def process_cpi_annual(csv_path: str | Path, parquet_path: str | Path) -> Path:
    """消費者物価指数 (2020年基準・全国・年平均・中分類) の CSV を Parquet に変換する。

    1行目の日本語ヘッダーを採用し、2〜6行目 (英語名・品目符号・連番・ウエイト) を
    スキップする。指数値のうち数値化できないもの (未調査期間の「…」等) は null にする。
    """
    df = pl.read_csv(io.StringIO(_read_cp932(csv_path)), skip_rows_after_header=5)
    return write_parquet(
        df.rename({df.columns[0]: "year"}).with_columns(
            pl.col("year").cast(pl.Utf8).str.strip_chars().cast(pl.Int64),
            pl.exclude("year").cast(pl.Float64, strict=False),
        ),
        parquet_path,
    )
