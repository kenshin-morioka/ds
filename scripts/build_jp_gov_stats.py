"""datasets/raw/ の公的統計 CSV を Parquet に変換して datasets/processed/ に配置する。

事前に scripts/fetch_jp_gov_stats.py で raw データを取得しておくこと。

Usage: uv run python scripts/build_jp_gov_stats.py
"""

from ds.processing.jp_gov_stats import (
    process_census_age_sex,
    process_census_population,
    process_cpi_annual,
)
from ds.utils.paths import PROCESSED_DIR, RAW_DIR


def main() -> None:
    dst = process_census_population(
        RAW_DIR / "census_population_pref" / "census_population_pref.csv",
        PROCESSED_DIR / "census_population_pref.parquet",
    )
    print(f"wrote {dst}")
    dst = process_census_age_sex(
        RAW_DIR / "census_population_age_sex" / "census_population_age_sex.csv",
        PROCESSED_DIR / "census_population_age_sex.parquet",
    )
    print(f"wrote {dst}")
    dst = process_cpi_annual(
        RAW_DIR / "cpi_2020base_annual" / "cpi_2020base_annual.csv",
        PROCESSED_DIR / "cpi_2020base_annual.parquet",
    )
    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
