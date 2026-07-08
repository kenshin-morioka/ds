# 取得済みデータセット一覧

各データセットの詳細（カラム定義・ライセンス・取得日）は `metadata/<dataset_name>.yml` が正。
ここでは概要と使いどころだけをまとめる。

## census_population_pref — 国勢調査 男女別人口

- **内容**: 国勢調査による男女別人口。全国 + 47都道府県 × 調査年（5年ごと）
- **期間**: 1920年（大正9年）〜2015年（980行）
- **出典**: 総務省統計局「国勢調査 時系列データ」（[e-Stat](https://www.e-stat.go.jp/stat-search/files?tstat=000001011777)、statInfId=000031524010）
- **注意点**:
  - 沖縄県は 1945〜1970年 が非調査のため人口が null
  - `pref_code = "00"` が全国値。都道府県集計時は除外すること
- **使いどころ**: 人口の長期トレンド、都道府県間比較、他統計の人口按分の分母

## census_population_age_sex — 国勢調査 年齢5歳階級・男女別人口

- **内容**: 国勢調査による年齢5歳階級（0～4歳〜110歳以上）× 男女別人口。全国のみ
- **期間**: 1920年（大正9年）〜2015年（395行）
- **出典**: 総務省統計局「国勢調査 時系列データ」（[e-Stat](https://www.e-stat.go.jp/stat-search/files?tstat=000001011777)、statInfId=000031524030）
- **注意点**:
  - `age_group = "総数"` の行が各年に含まれる。階級集計時は除外すること
  - 1945年は沖縄県を除く・年齢が数え年など、年により注記あり（raw 末尾の注記を参照）
- **使いどころ**: 人口ピラミッド、高齢化率の長期推移、コーホート分析

## cpi_2020base_annual — 消費者物価指数（CPI）

- **内容**: 2020年基準 消費者物価指数の中分類指数（全国・年平均）。総合・食料・住居・光熱など約60品目列（2020年 = 100）
- **期間**: 1970年〜2025年（56年 × 79列）
- **出典**: 総務省統計局「消費者物価指数 2020年基準 長期時系列データ」（[e-Stat](https://www.e-stat.go.jp/stat-search/files?toukei=00200573&tstat=000001150147)、statInfId=000032103936）
- **注意点**:
  - 未調査期間の値（「…」等）は null
  - 品目列名は日本語のまま（例: `総合`、`生鮮食品を除く総合`、`食料`）
- **使いどころ**: インフレ率の算出、名目値の実質化（デフレート）、品目別の価格動向比較

## wpp_population_age_sex — 世界の年齢・男女別人口（国連 WPP 2024）

- **内容**: 年齢5歳階級 × 男女別人口。raw は全地域、processed は G7（日米英独仏伊加）のみ
- **期間**: 1950年〜2100年（2023年までが実績値、2024年以降は中位推計。`variant` = Medium）
- **出典**: United Nations [World Population Prospects 2024](https://population.un.org/wpp/)（CC BY 3.0 IGO）
- **注意点**:
  - 原典は千人単位だが processed では人数に換算済み
  - 将来推計を含むため、実績のみ使う場合は `year <= 2023` で絞ること
- **使いどころ**: 主要先進国の人口ピラミッド比較、高齢化スピードの国際比較、日本の国勢調査データとの突合

## wdi_economic_indicators — 世界の主要経済指標（世界銀行 WDI）

- **内容**: GDP（現行米ドル）・1人当たり GDP・GDP 成長率・インフレ率・失業率の5指標を縦持ちで統合。全世界約200カ国+地域集計
- **期間**: 1960年〜（指標・国により異なる。値のない行は除去済み）
- **出典**: World Bank [World Development Indicators](https://data.worldbank.org/)（CC BY 4.0）
- **注意点**:
  - `iso3` には国のほか地域集計コード（`WLD`=世界、`OED`=OECD 等）も含まれる。国だけに絞る場合は注意
  - 単位は指標ごとに異なる（米ドル / %）。`indicator_code` で必ずフィルタして使う
- **使いどころ**: 経済成長・インフレ・失業の国際比較、人口データと組み合わせた一人当たり分析、日本の CPI との突合

## 共通事項

- **ライセンス**: 出典記載により利用・再配布可（e-Stat 利用規約 / CC BY 3.0 IGO / CC BY 4.0。詳細は各 `metadata/*.yml`）
- **再取得**:
  - 日本の統計: `uv run python scripts/fetch_jp_gov_stats.py` → `uv run python scripts/build_jp_gov_stats.py`
  - 世界の統計: `uv run python scripts/fetch_world_stats.py` → `uv run python scripts/build_world_stats.py`
- **加工内容**: エンコーディング変換（Shift_JIS → UTF-8）、注記行・メタ行の除去、非数値の null 化、縦持ち化・単位換算。詳細は `src/ds/processing/`
