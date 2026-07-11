"""不動産価格指数（住宅）の raw (Excel) -> processed Parquet 変換。"""

import datetime
import re
from pathlib import Path

import openpyxl
import polars as pl

from ds.processing.convert import write_parquet

# 各シートは 4 物件種別 × (指数, 変化率%, サンプル数) の 13 列構成 (先頭列は年月)
_PROPERTY_TYPES = [
    ("住宅総合", 1),
    ("住宅地", 4),
    ("戸建住宅", 7),
    ("マンション（区分所有）", 10),
]
_SERIES_SUFFIXES = {"原系列": "original", "季節調整": "seasonally_adjusted"}
_DATA_START_ROW = 9  # 0-8 行目はタイトル・ヘッダー

# シート名は「<地域名(日本語)><地域名(英語)><系列種別>」(例: 東京都Tokyo原系列)
_SHEET_NAME_RE = re.compile(r"^(?P<ja>[^A-Za-z]+)(?P<en>.*?)(?P<series>原系列|季節調整)$")


def process_property_price_index(xlsx_path: str | Path, parquet_path: str | Path) -> Path:
    """不動産価格指数（住宅）の Excel を縦持ちの Parquet に変換する。

    地域別シート (原系列・季節調整) を統合する。変化率 (change_pct) の意味は系列で異なり、
    原系列は対前年同月比、季節調整済は対前月比。日付セルは月内の中途半端な日を含むため
    月初日に正規化する。指数が空の行 (集計対象外の期間) は除く。
    """
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    records = []
    for sheet_name in wb.sheetnames:
        m = _SHEET_NAME_RE.match(sheet_name)
        if m is None:
            continue  # 区切り用シート ('----->>原系列' 等)
        region_ja, region_en = m.group("ja"), m.group("en").strip()
        series = _SERIES_SUFFIXES[m.group("series")]
        rows = wb[sheet_name].iter_rows(values_only=True)
        for row in rows:
            if not isinstance(row[0], datetime.datetime):
                continue  # ヘッダー行・末尾の注記行
            month = row[0].date().replace(day=1)
            for property_type, col in _PROPERTY_TYPES:
                if row[col] is None:
                    continue
                records.append(
                    {
                        "region": region_ja,
                        "region_en": region_en,
                        "series": series,
                        "property_type": property_type,
                        "month": month,
                        "index": float(row[col]),
                        "change_pct": None if row[col + 1] is None else float(row[col + 1]),
                        "samples": None if row[col + 2] is None else int(row[col + 2]),
                    }
                )
    wb.close()
    df = pl.DataFrame(records).sort("region", "series", "property_type", "month")
    return write_parquet(df, parquet_path)
