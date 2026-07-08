"""e-Stat (政府統計の総合窓口) からの統計表ファイル取得。"""

from pathlib import Path
from urllib.request import urlopen

# fileKind=1 が CSV 形式
DOWNLOAD_URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={stat_inf_id}&fileKind=1"


def download_estat_csv(stat_inf_id: str, dest: str | Path) -> Path:
    """e-Stat の統計表 CSV をダウンロードして保存する。

    対象表に CSV 提供がない場合はエラーページ (HTML) が返るため、
    その場合は ValueError を送出する。
    """
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = DOWNLOAD_URL.format(stat_inf_id=stat_inf_id)
    with urlopen(url) as res:
        data = res.read()
    if data.lstrip()[:1] == b"<":
        raise ValueError(f"statInfId={stat_inf_id} は CSV 提供がありません (HTML が返却された)")
    dest.write_bytes(data)
    return dest
