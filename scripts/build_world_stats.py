"""datasets/raw/ の世界統計 (WPP・WDI) を Parquet に変換して datasets/processed/ に配置する。

事前に scripts/fetch_world_stats.py で raw データを取得しておくこと。

Usage: uv run python scripts/build_world_stats.py
"""

from ds.processing.world_stats import process_wdi_indicators, process_wpp_population
from ds.utils.paths import PROCESSED_DIR, RAW_DIR


def main() -> None:
    dst = process_wpp_population(
        RAW_DIR / "wpp_population_age_sex" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz",
        PROCESSED_DIR / "wpp_population_age_sex_g7.parquet",
    )
    print(f"wrote {dst}")
    dst = process_wdi_indicators(
        sorted((RAW_DIR / "wdi_economic_indicators").glob("*.zip")),
        PROCESSED_DIR / "wdi_economic_indicators.parquet",
    )
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
