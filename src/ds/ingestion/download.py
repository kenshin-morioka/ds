"""HTTP での汎用ファイル取得。"""

from pathlib import Path
from urllib.request import Request, urlopen

# デフォルト UA はサイトによって拒否されるため明示する
USER_AGENT = "ds-datalake/0.1 (personal data lake; github.com/kenshin-morioka/ds)"


def download_file(url: str, dest: str | Path) -> Path:
    """URL からファイルをダウンロードして保存する。"""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req) as res, open(dest, "wb") as f:
        while chunk := res.read(1 << 20):
            f.write(chunk)
    return dest
