"""Bugs found by the headless run check (2026-10-17): each test failed before its fix."""
import re
from datetime import datetime, timedelta, timezone

import pytest

pytest.importorskip("PySide6.QtWidgets")
from PySide6.QtCore import QUrl  # noqa: E402

from lumen import backup, checker, paths, views  # noqa: E402
from lumen.content import load_course  # noqa: E402
from lumen.db import Database  # noqa: E402
from lumen.study import Card, Question  # noqa: E402

COURSE = load_course(paths.CONTENT)


@pytest.mark.parametrize("lesson", COURSE.lessons, ids=[l.id for l in COURSE.lessons])
def test_every_lesson_page_renders(lesson):
    assert all(isinstance(o, str) for o in lesson.objectives), lesson.objectives
    views.lesson_page(COURSE, lesson, completed=False, verified=False)


def test_ampersand_in_quiz_choice_is_shown_not_a_shortcut(app, tmp_path):
    from lumen.ui.quiz_widget import QuizWidget
    qw = QuizWidget(Database(tmp_path / "t.db"), {})
    qw.start([Question("q", "L", "mcq", "Which?", ["a & b", "a and b"], 0)], "T")
    buttons = qw.group.buttons()
    assert all(b.shortcut().isEmpty() for b in buttons)
    assert buttons[0].text().replace("&&", "&") == "a & b"


def test_passing_run_keeps_needed_solution(win, tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "ROOT", tmp_path)  # learner work files go under tmp_path
    lesson, ex = next((l, x) for l in COURSE.lessons for x in l.exercises if x.auto_checked)
    key = views.exercise_key(lesson, ex)
    win._on_link(QUrl(f"lumen:exercise?lesson={lesson.id}&id={ex.id}&status=needed_solution"))
    path = checker.work_file(lesson.id, lesson.week, ex.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(re.findall(r"```python\n(.*?)```", ex.solution, re.S)), encoding="utf-8")
    win._on_link(QUrl(f"lumen:excheck?lesson={lesson.id}&id={ex.id}"))
    assert win.db.latest_runs()[key]["passed"] == len(ex.checks)
    assert win.db.exercise_statuses()[key] == "needed_solution"


def test_card_counter_counts_cards_not_repeats(app, tmp_path):
    from lumen.ui.cards_widget import CardsWidget
    db = Database(tmp_path / "t.db")
    cards = [Card("c1", "L", "f1", "b1"), Card("c2", "L", "f2", "b2")]
    db.activate_cards({"L": [c.key for c in cards]}, "2026-01-01")
    cw = CardsWidget(db)
    cw.start(cards)
    for grade in ("again", "good", "good"):  # c1 missed, c2, then c1 again
        cw._reveal()
        cw._grade(grade)
    assert not cw.queue
    assert len(cw.seen) == 2


def test_checker_ignores_output_printed_after_the_checks(tmp_path):
    f = tmp_path / "late.py"
    f.write_text("import atexit\natexit.register(lambda: print('bye'))\nx = 1\n", encoding="utf-8")
    run = checker.run_checks(f, [{"name": "x is 1", "code": "assert student.x == 1"}])
    assert run["error"] is None, run["error"]
    assert run["passed"] == 1


def test_note_search_treats_underscore_literally(tmp_path):
    db = Database(tmp_path / "t.db")
    db.set_note("L", "uses learning-rate")
    assert db.search_notes(["learning_rate"]) == []
    db.set_note("M", "uses learning_rate and 100%")
    assert [r["lesson_id"] for r in db.search_notes(["learning_rate"])] == ["M"]


@pytest.mark.parametrize("url", ["lumen:resolve?id=abc", "lumen:transcript?id=x&n=abc"])
def test_malformed_links_are_ignored(win, url):
    win._on_link(QUrl(url))  # no exception


def test_report_date_is_the_local_date(tmp_path):
    db = Database(tmp_path / "t.db")
    rid = db.add_error_report("w01-00-welcome", "typo")
    offset = datetime.now().astimezone().utcoffset()
    if not offset:
        pytest.skip("UTC machine: the local and UTC dates never differ")
    # a UTC time just before (east of UTC) or just after (west) midnight: the local date differs
    utc = datetime(2026, 10, 16, 23, 59, tzinfo=timezone.utc) if offset > timedelta(0) else \
        datetime(2026, 10, 17, 0, 1, tzinfo=timezone.utc)
    db.conn.execute("UPDATE error_reports SET created_at=? WHERE id=?", (utc.isoformat(timespec="seconds"), rid))
    local = utc.astimezone().date().isoformat()
    assert local != utc.date().isoformat()
    assert f"report #{rid}, {local}" in backup.reports_markdown(db, COURSE)
    assert local in views.reports_page(COURSE, db.open_error_reports())


def test_weak_topics_ignore_removed_questions_and_exercises(win, monkeypatch):
    lid = "w01-00-welcome"
    for n in range(3):  # ids no longer in the content
        win.db.record_answer(lid, f"gone-{n}", False)
        win.db.set_exercise_status(f"{lid}:gone-{n}", lid, "needed_solution")
    pages = []
    monkeypatch.setattr(win, "_page", pages.append)
    win.show_home()
    assert "quiz 0/3 right" not in pages[-1]
    assert "needed the solution in" not in pages[-1]
