"""国土交通省サイトからの統計ファイル取得。"""

import re
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from ds.ingestion.download import USER_AGENT

# 不動産価格指数の公表ページ。Excel へのリンクは公表のたびに張り替わる可能性があるため、
# 直リンクを固定せずページから毎回抽出する
PROPERTY_PRICE_INDEX_PAGE = "https://www.mlit.go.jp/totikensangyo/totikensangyo_tk5_000085.html"

# 「不動産価格指数（住宅）」(全角括弧) の直後にある Excel リンクを探す。
# ページ下部の正誤表は半角括弧表記のためマッチしない
_RESIDENTIAL_XLSX_RE = re.compile(
    r"不動産価格指数（住宅）.{0,300}?href=\"([^\"]+\.xlsx)\"", re.DOTALL
)


def fetch_page(url: str = PROPERTY_PRICE_INDEX_PAGE) -> str:
    """公表ページの HTML を取得する。"""
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req) as res:
        return res.read().decode("utf-8", errors="replace")


def find_residential_index_url(html: str, base_url: str = PROPERTY_PRICE_INDEX_PAGE) -> str:
    """公表ページの HTML から不動産価格指数（住宅）の Excel URL を抽出する。"""
    m = _RESIDENTIAL_XLSX_RE.search(html)
    if m is None:
        raise ValueError(
            "不動産価格指数（住宅）の Excel リンクが見つかりません (ページ構成の変更?)"
        )
    return urljoin(base_url, m.group(1))
