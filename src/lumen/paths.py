"""Project folders. LUMEN_ROOT overrides the root (used by tests)."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("LUMEN_ROOT", Path(__file__).resolve().parents[2]))
CONTENT = ROOT / "content"
DATA = ROOT / "data"
SOURCES = ROOT / "sources"
ASSETS = Path(__file__).resolve().parent / "assets"
DB_PATH = DATA / "lumen.db"
