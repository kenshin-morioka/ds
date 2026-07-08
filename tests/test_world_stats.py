"""世界統計 (国連 WPP・世界銀行 WDI) の raw -> Parquet 変換のテスト。

フィクスチャは実データと同じ構造の縮小版 (csv.gz / zip)。
"""

from pathlib import Path

from ds.ingestion.loaders import load_parquet
from ds.processing.world_stats import process_wdi_indicators, process_wpp_population

FIXTURES = Path(__file__).parent / "fixtures"


def test_process_wpp_population(tmp_path):
    parquet_path = process_wpp_population(
        FIXTURES / "wpp_population_age_sex_sample.csv.gz", tmp_path / "wpp.parquet"
    )
    df = load_parquet(parquet_path)
    # 指定国 (G7) 以外の行 (World 集計) は除かれる
    assert df.shape == (3, 9)
    assert set(df["iso3"].to_list()) == {"JPN", "USA"}
    jpn_2023 = df.filter((df["iso3"] == "JPN") & (df["year"] == 2023))
    # 千人単位 -> 人数に換算される
    assert jpn_2023["population_total"][0] == 6140592
    assert jpn_2023["age_group"][0] == "80-84"


def test_process_wdi_indicators(tmp_path):
    parquet_path = process_wdi_indicators(
        [FIXTURES / "wdi_indicator_sample.zip"], tmp_path / "wdi.parquet"
    )
    df = load_parquet(parquet_path)
    # 縦持ちに変換され、値のない国・年 (Aruba) は除かれる
    assert df.columns == ["country", "iso3", "indicator_name", "indicator_code", "year", "value"]
    assert df.shape == (2, 6)
    assert df["iso3"].to_list() == ["JPN", "JPN"]
    assert df["year"].to_list() == [1960, 1961]
    assert df["value"][0] == 44307342950.4
