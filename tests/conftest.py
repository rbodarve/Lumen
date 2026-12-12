"""Shared Qt fixtures for the UI tests."""
import os

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"  # must be set before Qt starts; conftest loads before any test module


@pytest.fixture(autouse=True)
def _own_settings_file(tmp_path, monkeypatch):
    """Tests never read or write the real data/settings.json."""
    from lumen import settings
    monkeypatch.setattr(settings, "FILE", tmp_path / "settings.json")


@pytest.fixture(scope="session")
def app():
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def win(app, tmp_path, monkeypatch):
    """The real main window on a temporary database and search index."""
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)  # never block on "Leave the quiz?"
    from lumen.content import load_course
    from lumen.db import Database
    from lumen.search import SearchIndex
    from lumen.ui.main_window import MainWindow
    course = load_course()
    db = Database(tmp_path / "t.db")
    si = SearchIndex(tmp_path / "s.db")
    si.index_course(course)
    w = MainWindow(course, db, si)
    yield w
    w.close()
    db.close()
    si.close()
