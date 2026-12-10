"""Project folders. LUMEN_ROOT overrides the root (used by tests)."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("LUMEN_ROOT", Path(__file__).resolve().parents[2]))
CURRICULA = ROOT / "content"          # one folder per curriculum
DEFAULT_CURRICULUM = "ai-ml-engineering"
SOURCES = ROOT / "sources"
ASSETS = Path(__file__).resolve().parent / "assets"


def content_dir(cid: str) -> Path:
    return CURRICULA / cid


def data_dir(cid: str) -> Path:
    return ROOT / "data" / cid


def db_path(cid: str) -> Path:
    return data_dir(cid) / "lumen.db"


CONTENT = content_dir(DEFAULT_CURRICULUM)
