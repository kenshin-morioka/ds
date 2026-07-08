# データ追加ルール

## フロー

1. `datasets/raw/<dataset_name>/` に取得した元データをそのまま保存（加工しない）
2. `metadata/<dataset_name>.yml` を作成（`metadata/tokyo_weather_2023.yml` をテンプレートとして利用）
3. `src/ds/ingestion/` に取得ロジック、`src/ds/processing/` に変換ロジックを実装
4. `scripts/` に変換スクリプトを追加し、Parquet を `datasets/processed/` に出力
5. テストを `tests/` に追加

## ルール

- 元データ（raw）は再取得できるよう、取得方法をメタデータかスクリプトに残す
- `datasets/` 配下（raw / processed / external）はすべて Git にコミットする
- ライセンス・出典・取得日は必ず `metadata/` に記録する
- 再配布が許可されていないライセンスのデータはコミットせず、取得スクリプトのみ残す
- GitHub の制約上、1 ファイル 100MB を超えるものはコミットできない（分割するか S3 移行を前倒しする）

## S3 への移行基準

`datasets/` の総容量が **10GB を超えたら S3 へ移行**する。

- ディレクトリ構造（`raw/` `processed/` `external/`）は S3 上でも維持する
- `src/ds/utils/paths.py` の参照先を切り替えるだけで済むようにする
- 移行後、Git 履歴の肥大化が問題になる場合は履歴の整理も検討する
