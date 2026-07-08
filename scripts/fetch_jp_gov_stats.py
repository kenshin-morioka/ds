"""e-Stat から日本の公的統計 CSV を取得して datasets/raw/ に保存する。

Usage: uv run python scripts/fetch_jp_gov_stats.py
"""

from ds.ingestion.estat import download_estat_csv
from ds.utils.paths import RAW_DIR

# dataset_name -> e-Stat statInfId
DATASETS = {
    # 国勢調査 時系列データ 男女別人口 - 全国・都道府県 (1920年〜)
    "census_population_pref": "000031524010",
    # 国勢調査 時系列データ 年齢5歳階級・男女別人口 - 全国 (1920年〜)
    "census_population_age_sex": "000031524030",
    # 消費者物価指数 2020年基準 中分類指数 全国 年平均 (1970年〜)
    "cpi_2020base_annual": "000032103936",
}


def main() -> None:
    for name, stat_inf_id in DATASETS.items():
        dest = download_estat_csv(stat_inf_id, RAW_DIR / name / f"{name}.csv")
        print(f"wrote {dest}")


if __name__ == "__main__":
    main()
