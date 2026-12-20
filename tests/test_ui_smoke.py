"""Offscreen smoke test of the real main window: clicks through the main actions with no visible window."""
import re
from datetime import date

import pytest

pytest.importorskip("PySide6.QtWidgets")
from datetime import timedelta

from PySide6.QtCore import QUrl
from qt_helpers import answer_first_question, page_text, wait_for

from lumen import checker
from lumen.study import Question


def test_complete_note_bookmark_and_time(win):
    db, lid = win.db, "w01-00-welcome"
    win._select_lesson(lid)
    assert win.current_lesson == lid
    win.act_complete.trigger()
    assert lid in db.completed_ids()
    assert win.current_lesson == lid  # marking complete keeps you on the lesson
    assert win.act_cards.text() == f"Review cards ({len(win.course.lesson(lid).cards)})"
    win.act_bookmark.trigger()
    assert db.bookmarked_ids() == [lid]
    win.notes.setPlainText("remember f-strings")
    win.show_home()  # switching away saves the pending note
    assert db.get_note(lid) == "remember f-strings"
    win.isActiveWindow = lambda: True
    win._tick()
    assert db.total_seconds() == 60  # no date lookup: safe across midnight


def test_quiz_ignores_empty_answer(win):
    win._select_lesson("w01-00-welcome")
    win.act_quiz.trigger()
    win.quiz._check()  # nothing selected yet
    assert win.quiz.checked is False and win.quiz.score == 0
    assert win.db.quiz_accuracy_by_lesson() == {}  # nothing recorded


def _short_quiz(win, typed):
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
    win._select_lesson("w01-00-welcome")
    win.act_quiz.trigger()
    win.quiz.view.page().internalLink.emit(QUrl("lumen:resource?id=python-tutorial-312"))
    assert win.stack.currentWidget() is win.view  # the link opened the resource card


def test_exercise_tracking_and_auto_check(win, tmp_path, monkeypatch):
    monkeypatch.setattr(checker, "work_file", lambda lid, week, eid, root=None: tmp_path / "work" / f"{lid}__{eid}.py")
    lesson = win.course.lesson("w01-00-welcome")
    lid = lesson.id
    auto = next(x for x in lesson.exercises if x.auto_checked)
    m1, m2 = [x.id for x in lesson.exercises if x is not auto][:2]
    key = f"{lid}:{auto.id}"
    win._select_lesson(lid)
    link = lambda s: win._on_link(QUrl(s))  # noqa: E731
    link(f"lumen:exercise?lesson={lid}&id={m1}&status=done")
    link(f"lumen:exercise?lesson={lid}&id={m2}&status=needed_solution")
    assert win.db.exercise_statuses() == {f"{lid}:{m1}": "done", f"{lid}:{m2}": "needed_solution"}
    link(f"lumen:exfile?lesson={lid}&id={auto.id}")
    f = tmp_path / "work" / f"{lid}__{auto.id}.py"
    assert f.exists() and auto.starter.strip() in f.read_text(encoding="utf-8")
    link(f"lumen:excheck?lesson={lid}&id={auto.id}")  # starter only: checks fail, not marked done
    assert wait_for(lambda: not win._checking, 30000)
    assert win.db.latest_runs()[key]["passed"] < len(auto.checks) and key not in win.db.exercise_statuses()
    f.write_text("\n\n".join(re.findall(r"```python\n(.*?)```", auto.solution, re.S)), encoding="utf-8")
    link(f"lumen:excheck?lesson={lid}&id={auto.id}")  # all checks pass -> marked done automatically
    assert wait_for(lambda: not win._checking, 30000)
    assert win.db.latest_runs()[key]["passed"] == len(auto.checks) and win.db.exercise_statuses()[key] == "done"
    assert win.stats()["exercises_attempted"] == 3


def test_malformed_exercise_link_is_ignored(win):
    win._on_link(QUrl("lumen:exercise?lesson=w01-00-welcome&id=e1&status=bogus"))
    win._on_link(QUrl("lumen:exercise?lesson=w01-00-welcome&id=no-such-exercise&status=done"))
    assert win.db.exercise_statuses() == {}


def test_practise_mistakes(win):
    win.db.record_answer("w01-00-welcome", "q1", False)
    win.db.record_answer("w01-00-welcome", "q2", True)
    win._on_link(QUrl("lumen:practice"))
    assert win.stack.currentWidget() is win.quiz and [q.id for q in win.quiz.questions] == ["q1"]


def test_orphan_cards_not_counted(win):
    win.db.activate_cards({"gone-lesson": ["gone-lesson:c1"]}, date.today().isoformat())
    win._update_card_count()
    assert win.act_cards.text() == "Review cards (0)"


def test_pace_in_stats_uses_the_plan_length(win):
    win.db.set_setting("start_date", (date.today() - timedelta(days=28)).isoformat())
    win.db.set_setting("total_weeks", "13")
    short = win.stats()["expected_week"]
    win.db.set_setting("total_weeks", "26")
    assert win.stats()["expected_week"] < short


def test_verify_button_follows_content_flag(win):
    lesson = next(l for l in win.course.lessons if l.verified)
    win._select_lesson(lesson.id)
    assert win.act_verified.isChecked() and win.act_verified.text() == "✓ Verified"
    assert not win.act_verified.isEnabled()  # the lesson file says verified; a tick can't undo that


def test_page_header_updates_after_mark_complete(win):
    win.show()
    lid = win.course.lessons[0].id
    win._select_lesson(lid)
    assert wait_for(lambda: "Week 1" in page_text(win))
    win.act_complete.trigger()
    assert wait_for(lambda: "✓ completed" in page_text(win))
    win.act_complete.trigger()
    assert wait_for(lambda: "✓ completed" not in page_text(win))


def test_reopening_current_lesson_highlights_it(win):
    lid = win.course.lessons[1].id
    win._select_lesson(lid)
    win.show_home()
    assert not win.tree.selectedItems()
    win._select_lesson(lid)  # e.g. a bookmark link on the home page
    assert win.current_lesson == lid
    assert [i.data(0, 257) for i in win.tree.selectedItems()] == [lid]


def test_set_pace_keeps_the_library_page(win, monkeypatch):
    from lumen.ui import main_window
    monkeypatch.setattr(main_window.PaceDialog, "exec", lambda self: 1)
    shown = []
    win.show_library()
    monkeypatch.setattr(win, "show_home", lambda: shown.append("home"))
    win._set_pace()
    assert shown == []
    win._home_shown = True
    win._set_pace()
    assert shown == ["home"]


def test_shortcuts_avoid_quit_and_new(win):
    assert win.act_quiz.shortcut().toString() == "Ctrl+T"
    assert win.act_notes.shortcut().toString() == "Ctrl+Shift+N"


def test_empty_search_says_so(win):
    win.run_search("   ")
    assert "Type a word" in win.statusBar().currentMessage()


def test_left_quiz_resumes_without_asking(win, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: pytest.fail("asked on leaving a quiz"))
    answer_first_question(win)
    lesson_id, title = win.current_lesson, win.quiz.title
    win.quiz._next()
    win.show_home()
    assert win.stack.currentWidget() is win.view
    win._select_lesson(lesson_id)
    win.act_quiz.trigger()
    assert win.stack.currentWidget() is win.quiz and win.quiz.title == title and win.quiz.i == 1  # same place
    other = next(l for l in win.course.lessons if l.questions and l.id != lesson_id)
    win.quiz.btn_back.click()
    win._select_lesson(other.id)
    win.act_quiz.trigger()
    assert win.quiz.title == other.title and win.quiz.i == 0  # a different quiz starts fresh


def test_quiz_resumes_by_lesson_not_title(win, monkeypatch):
    """Two lessons with the same title keep separate quizzes."""
    answer_first_question(win)
    first = win.current_lesson
    win.quiz._next()
    other = next(l for l in win.course.lessons if l.questions and l.id != first)
    monkeypatch.setattr(other, "title", win.quiz.title)
    win._select_lesson(other.id)
    win.act_quiz.trigger()
    assert win.quiz.i == 0 and win.quiz.questions[0].lesson_id == other.id


def test_uncompleted_lesson_hides_its_cards(win):
    lesson = next(l for l in win.course.lessons if l.cards)
    win._select_lesson(lesson.id)
    win.act_complete.trigger()
    ids = {card.key for card in lesson.cards}
    assert ids <= {card.key for card in win._due_cards()}
    win.act_complete.trigger()  # un-complete
    assert not ids & {card.key for card in win._due_cards()}
    assert all(win.db.card_state(i) for i in ids)  # schedule kept for when the lesson is completed again
    win.act_complete.trigger()
    assert ids <= {card.key for card in win._due_cards()}


@pytest.mark.parametrize("url", ["lumen:resolve?id=abc", "lumen:transcript?id=x&n=abc"])
def test_malformed_links_are_ignored(win, url):
    win._on_link(QUrl(url))  # no exception
