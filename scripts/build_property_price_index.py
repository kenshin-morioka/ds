"""不動産価格指数（住宅）の raw (Excel) から processed Parquet を再生成する。

Usage: uv run python scripts/build_property_price_index.py
"""

from ds.processing.property_price_index import process_property_price_index
from ds.utils.paths import PROCESSED_DIR, RAW_DIR


def main() -> None:
    dest = process_property_price_index(
        RAW_DIR / "property_price_index_residential" / "fudousan_kakaku_shisu_jutaku.xlsx",
        PROCESSED_DIR / "property_price_index_residential.parquet",
    )
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
