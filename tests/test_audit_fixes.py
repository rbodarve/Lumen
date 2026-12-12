"""Fixes from the 2026-12-12 UI audit (main window, without the curriculum picker)."""
from datetime import date, timedelta

import pytest

from lumen.study import expected_week

pytest.importorskip("PySide6.QtWidgets")


def _wait_for(cond, ms=5000):
    from PySide6.QtCore import QEventLoop, QTimer
    for _ in range(ms // 50):
        if cond():
            return True
        loop = QEventLoop()
        QTimer.singleShot(50, loop.quit)
        loop.exec()
    return cond()


def _page_text(win):
    box = {}
    win.view.page().toPlainText(lambda t: box.setdefault("t", t))
    _wait_for(lambda: "t" in box)
    return box.get("t", "")


def test_pace_plan_length_stretches_the_course():
    mon = date(2026, 9, 21)
    after_12_days = date(2026, 10, 5)  # two 6-day study weeks done
    assert expected_week(mon, after_12_days, 6, 13, 13) == 3.0
    assert expected_week(mon, after_12_days, 6, 26, 13) == 2.0  # twice the weeks: half the speed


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
    assert _wait_for(lambda: "Week 1" in _page_text(win))
    win.act_complete.trigger()
    assert _wait_for(lambda: "✓ completed" in _page_text(win))
    win.act_complete.trigger()
    assert _wait_for(lambda: "✓ completed" not in _page_text(win))


def test_reopening_current_lesson_highlights_it(win):
    lid = win.course.lessons[1].id
    win._select_lesson(lid)
    win.show_home()
    assert not win.tree.selectedItems()
    win._select_lesson(lid)  # e.g. a bookmark link on the home page
    assert win.current_lesson == lid
    assert [i.data(0, 257) for i in win.tree.selectedItems()] == [lid]


def test_quiz_feedback_box_has_room(win):
    win.resize(1320, 840)
    win.show()
    win._select_lesson(win.course.lessons[0].id)
    win.act_quiz.trigger()
    quiz, compact = win.quiz, win.quiz.view.height()
    q = quiz.questions[0]
    quiz.group.button(int(q.answer) if q.type == "mcq" else q.answer[0]).setChecked(True)
    quiz._check()
    assert quiz.view.height() > compact + 80  # feedback: explanation + "See:" source fit without inner scrolling
    quiz._next()
    assert quiz.view.height() == compact  # next question: compact again, choices close to it


def test_card_grade_buttons_reset_for_next_card(win):
    lesson = next(l for l in win.course.lessons if len(l.cards) >= 2)
    win._select_lesson(lesson.id)
    win.act_complete.trigger()  # activates the lesson's cards
    win.cards.start(win._due_cards())
    win.cards._reveal()
    win.cards.grade_buttons["good"].click()
    assert [b.text() for b in win.cards.grade_buttons.values()] == ["Again", "Hard", "Good", "Easy"]
    assert "this session" in win.cards.progress.text()


def test_week_page_links_its_lessons():
    from lumen import views
    from lumen.content import load_course
    course = load_course()
    html = views.week_page(course, course.weeks[0], set())
    assert f"lumen:lesson?id={course.weeks[0].lessons[0].id}" in html


def test_progress_bar_rounds_down():
    from lumen import views
    assert "(99%)" in views.bar_html(199, 200)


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


def _answer_first_question(win):
    win._select_lesson(next(l for l in win.course.lessons if len(l.questions) >= 2).id)
    win.act_quiz.trigger()
    q = win.quiz.questions[0]
    win.quiz.group.button(int(q.answer) if q.type == "mcq" else q.answer[0]).setChecked(True)
    win.quiz._check()


def test_leaving_a_quiz_asks_first(win, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    asked = []
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: asked.append(1) or QMessageBox.StandardButton.No)
    _answer_first_question(win)
    win.show_home()
    win.quiz.btn_back.click()
    assert len(asked) == 2 and win.stack.currentWidget() is win.quiz  # "No" keeps the quiz
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: asked.append(1) or QMessageBox.StandardButton.Yes)
    win.show_home()
    assert len(asked) == 3 and win.stack.currentWidget() is win.view


def test_unstarted_quiz_leaves_without_asking(win, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: pytest.fail("asked without answers"))
    win._select_lesson(win.course.lessons[0].id)
    win.act_quiz.trigger()
    win.show_home()
    assert win.stack.currentWidget() is win.view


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
