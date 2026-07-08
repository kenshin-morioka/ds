# ds — 個人データレイク & データサイエンスリポジトリ

## まず読むもの

- `README.md` — 技術スタック・ディレクトリ構成・開発コマンド
- `docs/adding-datasets.md` — データ追加のフローとルール（データ追加タスクでは必読）
- `docs/datasets.md` — 取得済みデータセットの概要・注意点・再取得方法
- `metadata/<dataset_name>.yml` — 各データセットの出典・ライセンス・カラム定義（ここが正）

## よく使うコマンド

```bash
uv run pytest                                  # テスト
uv run ruff check                              # Lint
uv run python scripts/fetch_jp_gov_stats.py    # 日本の統計を再取得 → build_jp_gov_stats.py で Parquet 化
uv run python scripts/fetch_world_stats.py     # 世界の統計を再取得 → build_world_stats.py で Parquet 化
```

## データ追加の勘所

- raw は無加工で保存し、加工は `src/ds/processing/` で行う（raw から Parquet を再生成できる状態を保つ）
- `datasets/` はデータ本体ごと Git にコミットする（再配布不可ライセンスのみ除外、1ファイル100MB上限）
- `metadata/<dataset_name>.yml` と `docs/datasets.md` の更新をデータ追加とセットで行う
- テストはネットワークに依存させず、実データと同構造の縮小フィクスチャ（`tests/fixtures/`）で加工ロジックを検証する

## 取得元ごとの注意

- **e-Stat**: CSV は `file-download?statInfId=...&fileKind=1`。CSV 非提供の表（人口推計・労働力調査の長期時系列など）は HTML が返る（Excel のみ提供）。CSV は Shift_JIS (cp932) で、末尾に注記行・ヘッダー後にメタ行が混ざる
- **国連 WPP**: csv.gz 直リンク。2年ごとの改訂でファイル名（WPP2024 → WPP2026 等）が変わるため fetch スクリプトの URL 更新が必要
- **世界銀行 WDI**: `api.worldbank.org/v2/en/indicator/<code>?downloadformat=csv`（zip）。`iso3` に地域集計コード（WLD 等）が混ざる
- いずれもキー不要。新規取得元でも「キー不要の公式直リンク + 出典・ライセンスを metadata に記録」を優先する

## Git 運用

- main への直接コミット・push は禁止（hook でブロックされる）。必ずブランチ → push → PR
- pre-push hook が ruff + pytest を実行する。コミット前にローカルでも両方通すこと
