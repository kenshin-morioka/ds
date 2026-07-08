"""国連 WPP・世界銀行 WDI から世界の人口・経済データを取得して datasets/raw/ に保存する。

Usage: uv run python scripts/fetch_world_stats.py
"""

from ds.ingestion.download import download_file
from ds.utils.paths import RAW_DIR

# 国連 世界人口推計 (WPP 2024) 年齢5歳階級・男女別人口 (中位推計、全地域)
WPP_URL = (
    "https://population.un.org/wpp/assets/Excel%20Files/"
    "1_Indicator%20(Standard)/CSV_FILES/WPP2024_PopulationByAge5GroupSex_Medium.csv.gz"
)

# 世界銀行 WDI (World Development Indicators) の取得対象指標コード
WDI_INDICATORS = [
    "NY.GDP.MKTP.CD",  # GDP (現行米ドル)
    "NY.GDP.PCAP.CD",  # 1人当たり GDP (現行米ドル)
    "NY.GDP.MKTP.KD.ZG",  # GDP 成長率 (年率%)
    "FP.CPI.TOTL.ZG",  # インフレ率 (消費者物価、年率%)
    "SL.UEM.TOTL.ZS",  # 失業率 (労働力人口比%、ILO 推計)
]
WDI_URL = "https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv"


def main() -> None:
    dest = download_file(
        WPP_URL,
        RAW_DIR / "wpp_population_age_sex" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz",
    )
    print(f"wrote {dest}")
    for code in WDI_INDICATORS:
        dest = download_file(
            WDI_URL.format(code=code),
            RAW_DIR / "wdi_economic_indicators" / f"{code}.zip",
        )
        print(f"wrote {dest}")


if __name__ == "__main__":
    main()
