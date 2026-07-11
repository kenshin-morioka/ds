"""不動産価格指数（住宅）の URL 抽出・raw -> Parquet 変換のテスト。

フィクスチャは実データと同じ構造の縮小版 Excel (地域2シート + 区切りシート)。
"""

import datetime
from pathlib import Path

import pytest

from ds.ingestion.loaders import load_parquet
from ds.ingestion.mlit import find_residential_index_url
from ds.processing.property_price_index import process_property_price_index

FIXTURES = Path(__file__).parent / "fixtures"

# 公表ページの該当部分を模した HTML。正誤表 (半角括弧) は対象外であること
PAGE_HTML = """
<table>
<tr><td>不動産価格指数（住宅）</td>
<td><a href="/totikensangyo/content/001473668.xlsx">Excel</a></td></tr>
<tr><td>不動産価格指数（商業用不動産）</td>
<td><a href="/common/001465568.xlsx">Excel</a></td></tr>
</table>
<p>(正誤表)不動産価格指数(住宅)_4月30日公表分
<a href="/totikensangyo/content/001742351.xlsx">Excel</a></p>
"""


def test_find_residential_index_url():
    url = find_residential_index_url(PAGE_HTML)
    assert url == "https://www.mlit.go.jp/totikensangyo/content/001473668.xlsx"


def test_find_residential_index_url_not_found():
    with pytest.raises(ValueError):
        find_residential_index_url("<html>no links</html>")


def test_process_property_price_index(tmp_path):
    parquet_path = process_property_price_index(
        FIXTURES / "property_price_index_residential_sample.xlsx", tmp_path / "ppi.parquet"
    )
    df = load_parquet(parquet_path)
    assert df.columns == [
        "region",
        "region_en",
        "series",
        "property_type",
        "month",
        "index",
        "change_pct",
        "samples",
    ]
    # 東京都原系列: 3行 × 4種別のうちマンション等が空の 1984年 は 2 種別のみ -> 10 行
    # 全国季節調整: 1行 × 4種別 -> 4 行。区切りシート・注記行は無視される
    assert df.shape == (14, 8)
    assert set(df["region"].to_list()) == {"東京都", "全国"}

    tokyo_condo = df.filter(
        (df["region"] == "東京都")
        & (df["series"] == "original")
        & (df["property_type"] == "マンション（区分所有）")
    )
    assert tokyo_condo["month"].to_list() == [
        datetime.date(2025, 11, 1),
        datetime.date(2025, 12, 1),
    ]
    assert tokyo_condo["index"].to_list() == [231.47, 230.94]
    assert tokyo_condo["change_pct"].to_list() == [9.17, 9.81]
    assert tokyo_condo["samples"].to_list() == [1049, 580]

    # 日付セルの中途半端な日 (1984-04-25) は月初に正規化される
    first = df.filter(df["region"] == "東京都").sort("month").head(1)
    assert first["month"][0] == datetime.date(1984, 4, 1)
