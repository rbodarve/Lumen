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
