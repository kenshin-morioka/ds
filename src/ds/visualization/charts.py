"""Plotly による共通チャート生成。"""

import plotly.express as px
import polars as pl


def line_chart(df: pl.DataFrame, x: str, y: str, title: str = ""):
    """Polars DataFrame から折れ線グラフを作成する。"""
    return px.line(df.to_pandas(), x=x, y=y, title=title, markers=True)


def bar_chart(df: pl.DataFrame, x: str, y: str, title: str = ""):
    """Polars DataFrame から棒グラフを作成する。"""
    return px.bar(df.to_pandas(), x=x, y=y, title=title)
