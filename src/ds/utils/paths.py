"""リポジトリ内の標準パスを一元管理する。"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DATASETS_DIR = REPO_ROOT / "datasets"
RAW_DIR = DATASETS_DIR / "raw"
PROCESSED_DIR = DATASETS_DIR / "processed"
EXTERNAL_DIR = DATASETS_DIR / "external"
METADATA_DIR = REPO_ROOT / "metadata"
