# データ追加ルール

## フロー

1. `datasets/raw/<dataset_name>/` に取得した元データをそのまま保存（加工しない）
2. `metadata/<dataset_name>.yml` を作成（`metadata/tokyo_weather_2023.yml` をテンプレートとして利用）
3. `src/ds/ingestion/` に取得ロジック、`src/ds/processing/` に変換ロジックを実装
4. `scripts/` に変換スクリプトを追加し、Parquet を `datasets/processed/` に出力
5. テストを `tests/` に追加

## ルール

- 元データ（raw）は再取得できるよう、取得方法をメタデータかスクリプトに残す
- Parquet は raw から再生成可能なので Git に含めない
- サンプル以外のデータは Git にコミットしない（`.gitignore` 済み）
- ライセンス・出典・取得日は必ず `metadata/` に記録する
- 巨大データは将来的に S3 / Cloudflare R2 等の外部ストレージへ移行する
