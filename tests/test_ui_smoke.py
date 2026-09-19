"""Offscreen smoke test of the real main window: clicks through the main actions with no visible window."""
import os
from datetime import date

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"  # must be set before Qt starts
from lumen import qtenv  # noqa: E402

qtenv.configure()
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from lumen.content import load_course  # noqa: E402
from lumen.db import Database  # noqa: E402
from lumen.search import SearchIndex  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def win(app, tmp_path):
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


def test_complete_note_bookmark_and_time(win):
    db, lid = win.db, "w01-00-welcome"
    win._select_lesson(lid)
    assert win.current_lesson == lid
    win.act_complete.trigger()
    assert lid in db.completed_ids()
    assert win.current_lesson == lid  # marking complete keeps you on the lesson
    assert win.act_cards.text() == "Review cards (3)"
    win.act_bookmark.trigger()
    assert db.bookmarked_ids() == [lid]
    win.notes.setPlainText("remember f-strings")
    win.show_home()  # switching away saves the pending note
    assert db.get_note(lid) == "remember f-strings"
    win.isActiveWindow = lambda: True
    win._tick()
    assert db.seconds_on(date.today().isoformat()) == 60


def test_quiz_ignores_empty_answer(win):
    win._select_lesson("w01-00-welcome")
    win.act_quiz.trigger()
    win.quiz._check()  # nothing selected yet
    assert win.quiz.checked is False and win.quiz.score == 0
    assert win.db.quiz_accuracy_by_lesson() == {}  # nothing recorded


def test_week_quiz_returns_to_week(win):
    win.tree.setCurrentItem(win.tree.topLevelItem(0))  # week 1
    assert win.current_week == 1 and win.current_lesson is None
    win.act_quiz.trigger()
    assert win.stack.currentWidget() is win.quiz
    win.quiz.finished.emit()
    assert win.stack.currentWidget() is win.view and win.current_week == 1


def test_orphan_cards_not_counted(win):
    win.db.activate_cards({"gone-lesson": ["gone-lesson:c1"]}, date.today().isoformat())
    win._update_card_count()
    assert win.act_cards.text() == "Review cards (0)"
