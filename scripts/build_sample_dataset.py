"""サンプル CSV を Parquet に変換して datasets/processed/ に配置する。

Usage: uv run python scripts/build_sample_dataset.py
"""

from ds.processing.convert import csv_to_parquet
from ds.utils.paths import PROCESSED_DIR, RAW_DIR


def main() -> None:
    src = RAW_DIR / "sample" / "tokyo_weather_2023.csv"
    dst = PROCESSED_DIR / "tokyo_weather_2023.parquet"
    csv_to_parquet(src, dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
