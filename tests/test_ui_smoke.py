"""Offscreen smoke test of the real main window: clicks through the main actions with no visible window."""
import os
from datetime import date

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"  # must be set before Qt starts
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


def _short_quiz(win, typed):
    from lumen.study import Question
    q = Question(id="s1", lesson_id="w01-00-welcome", type="short", prompt="Name it.", choices=[], answer=["for loop"])
    win.quiz.start([q], "t")
    win.quiz.line.setText(typed)
    win.quiz._check()
    return win.quiz


def test_short_exact_match_needs_no_verdict(win):
    quiz = _short_quiz(win, "For loop.")
    assert quiz.score == 1 and quiz.btn_next.isEnabled() and quiz.btn_yes.isHidden()
    assert win.db.quiz_accuracy_by_lesson() == {"w01-00-welcome": (1, 1)}


def test_short_miss_waits_for_verdict(win):
    quiz = _short_quiz(win, "a loop over items")
    assert not quiz.btn_yes.isHidden() and not quiz.btn_next.isEnabled()
    assert win.db.quiz_accuracy_by_lesson() == {}  # nothing recorded until the verdict


@pytest.mark.parametrize("right", [True, False])
def test_short_miss_records_verdict(win, right):
    quiz = _short_quiz(win, "a loop over items")
    (quiz.btn_yes if right else quiz.btn_no).click()
    assert quiz.score == int(right) and quiz.btn_next.isEnabled() and quiz.btn_yes.isHidden()
    assert win.db.wrong_questions() == ([] if right else [("w01-00-welcome", "s1")])


def test_week_quiz_returns_to_week(win):
    win.tree.setCurrentItem(win.tree.topLevelItem(0))  # week 1
    assert win.current_week == 1 and win.current_lesson is None
    win.act_quiz.trigger()
    assert win.stack.currentWidget() is win.quiz
    win.quiz.finished.emit()
    assert win.stack.currentWidget() is win.view and win.current_week == 1


def test_week_progress_bars_in_course_map(win):
    week1 = win.tree.topLevelItem(0)
    n_lessons = len(win.course.weeks[0].lessons)
    bar = win.tree.itemWidget(week1, 1)
    assert bar is not None and bar.maximum() == n_lessons and bar.value() == 0
    win._select_lesson("w01-00-welcome")
    win.act_complete.trigger()
    assert win.tree.itemWidget(win.tree.topLevelItem(0), 1).value() == 1
    empty = next((i for i, w in enumerate(win.course.weeks) if not w.lessons), None)
    if empty is not None:  # a week with no lessons yet has no bar
        assert win.tree.itemWidget(win.tree.topLevelItem(empty), 1) is None


def test_quiz_source_links_are_handled(win):
    from PySide6.QtCore import QUrl
    win._select_lesson("w01-00-welcome")
    win.act_quiz.trigger()
    win.quiz.view.page().internalLink.emit(QUrl("lumen:resource?id=python-tutorial-312"))
    assert win.stack.currentWidget() is win.view  # the link opened the resource card


def test_exercise_tracking_and_auto_check(win, tmp_path, monkeypatch):
    from PySide6.QtCore import QUrl
    from lumen import checker
    monkeypatch.setattr(checker, "work_file", lambda lid, week, eid, root=None: tmp_path / "work" / f"{lid}__{eid}.py")
    lid = "w01-00-welcome"
    win._select_lesson(lid)
    link = lambda s: win._on_link(QUrl(s))  # noqa: E731
    link(f"lumen:exercise?lesson={lid}&id=e1&status=done")
    link(f"lumen:exercise?lesson={lid}&id=e2&status=needed_solution")
    assert win.db.exercise_statuses() == {f"{lid}:e1": "done", f"{lid}:e2": "needed_solution"}
    link(f"lumen:exfile?lesson={lid}&id=e3")
    f = tmp_path / "work" / f"{lid}__e3.py"
    assert f.exists() and "def mean" in f.read_text()
    link(f"lumen:excheck?lesson={lid}&id=e3")  # starter only: checks fail, not marked done
    assert win.db.latest_runs()[f"{lid}:e3"]["passed"] < 3 and f"{lid}:e3" not in win.db.exercise_statuses()
    f.write_text("def mean(xs):\n    return sum(xs) / len(xs) if xs else 0.0\n")
    link(f"lumen:excheck?lesson={lid}&id=e3")  # all checks pass -> marked done automatically
    assert win.db.latest_runs()[f"{lid}:e3"]["passed"] == 3 and win.db.exercise_statuses()[f"{lid}:e3"] == "done"
    assert win.stats()["exercises_attempted"] == 3


def test_malformed_exercise_link_is_ignored(win):
    from PySide6.QtCore import QUrl
    win._on_link(QUrl("lumen:exercise?lesson=w01-00-welcome&id=e1&status=bogus"))
    win._on_link(QUrl("lumen:exercise?lesson=w01-00-welcome&id=no-such-exercise&status=done"))
    assert win.db.exercise_statuses() == {}


def test_practise_mistakes(win):
    from PySide6.QtCore import QUrl
    win.db.record_answer("w01-00-welcome", "q1", False)
    win.db.record_answer("w01-00-welcome", "q2", True)
    win._on_link(QUrl("lumen:practice"))
    assert win.stack.currentWidget() is win.quiz and [q.id for q in win.quiz.questions] == ["q1"]


def test_orphan_cards_not_counted(win):
    win.db.activate_cards({"gone-lesson": ["gone-lesson:c1"]}, date.today().isoformat())
    win._update_card_count()
    assert win.act_cards.text() == "Review cards (0)"
