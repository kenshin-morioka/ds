"""国交省 不動産価格指数（住宅）の Excel を取得して datasets/raw/ に保存する。

毎月末頃に約3ヶ月前の月分が公表される。Excel の URL は公表のたびに変わりうるため、
公表ページから「不動産価格指数（住宅）」のリンクを抽出してダウンロードする。

Usage: uv run python scripts/fetch_property_price_index.py
"""

from ds.ingestion.download import download_file
from ds.ingestion.mlit import fetch_page, find_residential_index_url
from ds.utils.paths import RAW_DIR


def main() -> None:
    url = find_residential_index_url(fetch_page())
    print(f"resolved {url}")
    dest = download_file(
        url, RAW_DIR / "property_price_index_residential" / "fudousan_kakaku_shisu_jutaku.xlsx"
    )
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
