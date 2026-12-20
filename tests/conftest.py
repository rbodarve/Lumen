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


@pytest.fixture(scope="session")
def course():
    """The default curriculum, loaded once. Tests must not change it."""
    from lumen.content import load_course
    return load_course()


@pytest.fixture(scope="session")
def courses():
    """Every curriculum by id, loaded once."""
    from lumen import paths
    from lumen.content import list_curricula, load_course
    return {cid: load_course(paths.content_dir(cid)) for cid in list_curricula()}


@pytest.fixture(scope="session")
def _search_db(course, tmp_path_factory):
    """The default curriculum's search index, built once; each window gets a copy."""
    from lumen.search import SearchIndex
    path = tmp_path_factory.mktemp("search") / "s.db"
    si = SearchIndex(path)
    si.index_course(course)
    si.close()
    return path


@pytest.fixture
def make_win(app, course, _search_db, tmp_path, monkeypatch):
    """Build real main windows on a temporary database and a copy of the search index."""
    import shutil

    from PySide6.QtWidgets import QMessageBox

    from lumen.db import Database
    from lumen.search import SearchIndex
    from lumen.ui.main_window import MainWindow
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.StandardButton.Yes)  # never block on a question dialog
    made = []

    def make(on_switch=None):
        n = len(made)
        shutil.copy(_search_db, tmp_path / f"s{n}.db")
        db, si = Database(tmp_path / f"t{n}.db"), SearchIndex(tmp_path / f"s{n}.db")
        made.append((MainWindow(course, db, si, on_switch=on_switch), db, si))
        return made[-1][0]
    yield make
    for w, db, si in made:
        w.close()
        db.close()
        si.close()


@pytest.fixture
def win(make_win):
    """The real main window on a temporary database and search index."""
    return make_win()
