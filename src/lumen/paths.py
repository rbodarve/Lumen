"""Project folders. LUMEN_ROOT overrides the root (used by tests)."""
import os
import sys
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


def move_legacy_data(root: Path = ROOT) -> None:
    """Before curricula, progress lived in data/lumen.db (and data/search.db). It belongs to the default
    curriculum: move it there once. Never overwrites: if both copies exist, the old one stays and is reported."""
    new_dir = root / "data" / DEFAULT_CURRICULUM
    for name in ("lumen.db", "search.db"):
        old, new = root / "data" / name, new_dir / name
        if not old.exists():
            continue
        if new.exists():
            print(f"lumen: {old} was not moved, because {new} already exists. Check which one holds your progress.",
                  file=sys.stderr)
            continue
        new_dir.mkdir(parents=True, exist_ok=True)
        old.replace(new)


CONTENT = content_dir(DEFAULT_CURRICULUM)
