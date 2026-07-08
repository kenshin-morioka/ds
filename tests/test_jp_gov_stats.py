"""日本の公的統計 (e-Stat) の raw CSV -> Parquet 変換のテスト。

フィクスチャは実データと同じ構造・エンコーディング (cp932) の縮小版。
"""

from pathlib import Path

from ds.ingestion.loaders import load_parquet
from ds.processing.jp_gov_stats import (
    process_census_age_sex,
    process_census_population,
    process_cpi_annual,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_process_census_population(tmp_path):
    parquet_path = process_census_population(
        FIXTURES / "census_population_pref_sample.csv", tmp_path / "census.parquet"
    )
    df = load_parquet(parquet_path)
    # 末尾の注記行 (列数不一致) は除去される
    assert df.shape == (4, 9)
    assert df.columns == [
        "pref_code",
        "pref_name",
        "era",
        "era_year",
        "year",
        "note",
        "population_total",
        "population_male",
        "population_female",
    ]
    zenkoku = df.filter(df["pref_code"] == "00")
    assert zenkoku["year"][0] == 1920
    assert zenkoku["population_total"][0] == 55963053
    # 非調査値 (「-」) は null になる
    okinawa_1945 = df.filter((df["pref_code"] == "47") & (df["year"] == 1945))
    assert okinawa_1945["population_total"][0] is None


def test_process_census_age_sex(tmp_path):
    parquet_path = process_census_age_sex(
        FIXTURES / "census_population_age_sex_sample.csv", tmp_path / "census_age.parquet"
    )
    df = load_parquet(parquet_path)
    # 末尾の注記行 (列数不一致) は除去される
    assert df.shape == (3, 7)
    assert df["age_group"].to_list() == ["総数", "0～4歳", "110歳以上"]
    assert df["population_total"][1] == 7457715


def test_process_cpi_annual(tmp_path):
    parquet_path = process_cpi_annual(
        FIXTURES / "cpi_2020base_annual_sample.csv", tmp_path / "cpi.parquet"
    )
    df = load_parquet(parquet_path)
    # 英語名・品目符号・連番・ウエイトの行はスキップされ、年次データのみ残る
    assert df.shape == (2, 4)
    assert df.columns[0] == "year"
    assert df["year"].to_list() == [1970, 2024]
    # 数値化できない値 (「…」) は null になる
    assert df["生鮮食品を除く総合"][0] is None
    assert df["総合"][1] == 108.5
