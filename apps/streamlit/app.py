"""サンプルデータ可視化アプリ。

Usage: uv run streamlit run apps/streamlit/app.py
"""

import streamlit as st
from ds.analysis.aggregate import query_parquet
from ds.ingestion.loaders import load_csv
from ds.processing.convert import csv_to_parquet
from ds.utils.paths import PROCESSED_DIR, RAW_DIR
from ds.visualization.charts import bar_chart, line_chart

st.set_page_config(page_title="ds sample", layout="wide")
st.title("東京の気象サンプルデータ")

csv_path = RAW_DIR / "sample" / "tokyo_weather_2023.csv"
parquet_path = PROCESSED_DIR / "tokyo_weather_2023.parquet"

if not parquet_path.exists():
    csv_to_parquet(csv_path, parquet_path)

df = load_csv(csv_path)

st.subheader("生データ (CSV)")
st.dataframe(df, width="stretch")

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        line_chart(df, x="date", y="avg_temp_c", title="月平均気温"),
        width="stretch",
    )
with col2:
    st.plotly_chart(
        bar_chart(df, x="date", y="precipitation_mm", title="月間降水量"),
        width="stretch",
    )

st.subheader("DuckDB による四半期集計 (Parquet)")
quarterly = query_parquet(
    parquet_path,
    """
    SELECT
        'Q' || CAST(quarter(date) AS VARCHAR) AS quarter,
        round(avg(avg_temp_c), 1) AS avg_temp_c,
        sum(precipitation_mm) AS total_precipitation_mm
    FROM dataset
    GROUP BY quarter
    ORDER BY quarter
    """,
)
st.dataframe(quarterly, width="stretch")
