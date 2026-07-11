# ds

個人用のデータレイク兼データサイエンスリポジトリ。
統計データ・オープンデータの収集・管理から、分析・可視化・機械学習までを一貫して行う。

## 公開ダッシュボード

分析結果は Streamlit Community Cloud でダッシュボードとして公開している。

**https://kenshin.streamlit.app**

- エントリポイントは [apps/streamlit/app.py](apps/streamlit/app.py)。main ブランチへのマージで自動的に再デプロイされる
- データを更新する場合は `make fetch && make build` で `datasets/processed/` の Parquet を再生成してコミットする
- 無料枠のため、しばらくアクセスがないとスリープする（初回アクセス時の起動に数十秒かかる）

## 技術スタック

- **言語・環境**: Python 3.12 / uv / Docker / Docker Compose
- **データ処理**: Polars / Pandas / DuckDB / PyArrow
- **機械学習**: scikit-learn / TensorFlow・Keras (optional)
- **可視化**: Matplotlib / Plotly / Streamlit
- **開発ツール**: pytest / Ruff

## ディレクトリ構成

```text
ds/
├── datasets/
│   ├── raw/          # 取得した元データ（無加工）
│   ├── processed/    # 分析用に加工したデータ（Parquet）
│   └── external/     # 外部参照データ
├── metadata/         # データセットごとの出典・ライセンス・カラム定義
├── notebooks/        # EDA 専用（本格的なロジックは書かない）
├── apps/streamlit/   # Streamlit アプリ
├── src/ds/           # Notebook・アプリから利用するライブラリ
│   ├── ingestion/    # データ取得
│   ├── processing/   # 加工・変換
│   ├── analysis/     # 集計・分析（DuckDB 等）
│   ├── visualization/# チャート生成
│   ├── ml/           # 機械学習
│   └── utils/        # 共通ユーティリティ（パス管理等）
├── scripts/          # CLI・定期実行スクリプト
├── docs/             # 設計資料・運用メモ
└── tests/            # テストコード
```

## セットアップ

```bash
git clone git@github.com:kenshin-morioka/ds.git
cd ds
make setup         # uv インストール（未導入時）→ 依存同期 → hook 有効化 → テスト実行
```

`make help` でタスク一覧（test / lint / fetch / build / notebook / streamlit 等）を表示できる。

TensorFlow / Keras が必要な場合のみ:

```bash
uv sync --extra tensorflow
```

## 開発方法

### uv（通常の開発）

```bash
uv run pytest                 # テスト
uv run ruff check             # Lint
uv run jupyter lab            # JupyterLab (http://localhost:8888)
uv run streamlit run apps/streamlit/app.py   # Streamlit (http://localhost:8501)
uv run python scripts/build_sample_dataset.py  # サンプル CSV -> Parquet 変換
```

### Docker Compose（再現環境・ML・CI 用）

普段の開発は uv を使い、Docker は再現可能な環境が必要なときに利用する。

```bash
docker compose up notebook    # JupyterLab: http://localhost:8888
docker compose up streamlit   # Streamlit:  http://localhost:8501
```

ホスト側ポートが競合する場合は環境変数で上書きできる:

```bash
STREAMLIT_PORT=8502 docker compose up streamlit
JUPYTER_PORT=8889 docker compose up notebook
```

## データ追加フロー

取得 → 加工 → 分析 → 可視化 の流れで進める。詳細は [docs/adding-datasets.md](docs/adding-datasets.md)。

1. **取得**: `src/ds/ingestion/` のロジックで `datasets/raw/` に保存
2. **加工**: `src/ds/processing/` で Parquet に変換し `datasets/processed/` へ
3. **分析**: `src/ds/analysis/`（DuckDB SQL）や Notebook で EDA
4. **可視化**: `src/ds/visualization/` / Streamlit アプリ

### CSV と Parquet を併用する理由

- **CSV (raw)**: 取得元の形式をそのまま保存し、人が直接確認できる・再現性の起点になる
- **Parquet (processed)**: 列指向で高速・型情報を保持・圧縮効率が高く、Polars / DuckDB との相性が良い

### データの Git 管理と S3 移行基準

`datasets/` 配下はすべて Git にコミットする。総容量が **10GB を超えたら S3 へ移行**する
（ディレクトリ構造は維持し、`src/ds/utils/paths.py` の参照先切り替えで対応できるようにする）。
1 ファイル 100MB を超えるものは GitHub にコミットできないため、分割するか移行を前倒しする。

### ライセンス・出典管理

データ本体とメタデータを分離する。各データセットの出典・ライセンス・取得日・更新頻度・カラム定義を
`metadata/<dataset_name>.yml` に必ず記録する（例: [metadata/tokyo_weather_2023.yml](metadata/tokyo_weather_2023.yml)）。

### notebooks と src の役割分担

- `notebooks/`: 試行錯誤・可視化・実験。使い捨て前提で、ロジックを閉じ込めない
- `src/ds/`: 再利用するロジックはすべてここに置き、Notebook からは import して使う

## Roadmap

- [ ] GitHub Actions による CI（pytest / ruff / Docker build）
- [ ] 実データセットの追加（e-Stat・気象庁などのオープンデータ）
- [ ] データ取得の定期実行（scheduler）
- [ ] データ総容量 10GB 超過時の S3 移行
- [ ] DuckDB ベースのローカルデータカタログ整備
- [ ] ML パイプラインのサンプル追加（scikit-learn → TensorFlow）
