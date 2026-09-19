"""Entry point: python -m lumen"""
from lumen import qtenv

qtenv.configure()  # before any PySide6 import

from lumen.ui.main_window import run  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run())
