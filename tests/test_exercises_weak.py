"""Exercise tracking, auto-checked exercises, practise-mistakes and combined weak topics."""
import re

import pytest
from PySide6.QtCore import QUrl

from lumen import checker, paths, views
from lumen.content import exercise_key, load_exercises
from lumen.db import Database
from lumen.study import weak_lessons
from qt_helpers import wait_for

CHECKS = [{"name": "adds", "code": "assert student.add(2, 3) == 5, f'got {student.add(2, 3)!r}'"},
          {"name": "prints hello", "code": "assert 'hello' in output"}]


def test_weak_lessons_combines_three_signals():
    weak = weak_lessons(quiz={"A": (1, 3), "B": (3, 3), "C": (0, 2)},       # A weak; B fine; C too few answers
                        cards={"B": (1, 3), "D": (0, 5)},                    # B: a third lapsed -> weak
                        exercises={"E": (1, 2), "F": (1, 3), "G": (1, 1)})   # E weak; F below half; G too few
    assert set(weak) == {"A", "B", "E"}
    assert "quiz 1/3 right" in weak["A"][0] and "flashcards" in weak["B"][0] and "solution" in weak["E"][0]


def test_db_exercise_status_runs_and_wrong_questions():
    db = Database(":memory:")
    db.set_exercise_status("L:e1", "L", "done")
    db.set_exercise_status("L:e2", "L", "needed_solution")
    db.set_exercise_status("L:e3", "L", "done")
    db.set_exercise_status("L:e3", "L", None)  # undo
    assert db.exercise_statuses() == {"L:e1": "done", "L:e2": "needed_solution"}
    assert db.exercise_stats_by_lesson() == {"L": (1, 2)}
    db.record_run("L:e1", "L", 1, 2, "{}")
    db.record_run("L:e1", "L", 2, 2, "{}")
    assert db.latest_runs()["L:e1"]["passed"] == 2
    db.record_answer("L", "q1", False)
    db.record_answer("L", "q2", False)
    db.record_answer("L", "q2", True)  # fixed later: no longer a mistake
    assert db.wrong_questions() == [("L", "q1")]
    db.activate_cards({"L": ["L:c1", "L:c2", "L:c3"]}, "2026-09-20")
    for card, grade in (("L:c1", 1), ("L:c2", 4), ("L:c3", 4), ("L:c1", 4)):  # c1 relearned
        db.save_review(card, grade, 2.5, 1, 1, "2026-09-21")
    assert db.card_lapses_by_lesson() == {"L": (0, 3)}


def test_checker_pass_fail_error_and_timeout(tmp_path):
    f = tmp_path / "ex.py"
    assert checker.ensure_file(f, "def add(a, b):\n    ...\n", "Add") is True
    assert checker.ensure_file(f, "overwritten?", "Add") is False  # never overwrites your work
    assert "def add" in f.read_text()
    r = checker.run_checks(f, CHECKS)
    assert (r["passed"], r["total"]) == (0, 2) and "got None" in r["results"][0]["msg"]
    f.write_text("def add(a, b):\n    return a + b\nprint('hello world')\n")
    r = checker.run_checks(f, CHECKS)
    assert (r["passed"], r["total"]) == (2, 2) and r["error"] is None and "hello" in r["output"]
    f.write_text("raise ValueError('boom')\n")
    r = checker.run_checks(f, CHECKS)
    assert r["passed"] == 0 and "boom" in r["error"]
    f.write_text("while True:\n    pass\n")
    r = checker.run_checks(f, CHECKS, timeout=2)
    assert r["passed"] == 0 and "longer than 2 s" in r["error"]
    assert "Create my file" in checker.run_checks(tmp_path / "missing.py", CHECKS)["error"]


def test_work_file_location(tmp_path):
    p = checker.work_file("w01-00-welcome", 1, "e3", root=tmp_path)
    assert p == tmp_path / "work" / "week-01" / "w01-00-welcome__e3.py"


def test_checks_with_syntax_errors_are_rejected_at_load(tmp_path):
    f = tmp_path / "01-x.exercises.yaml"
    f.write_text("exercises:\n  - id: a\n    prompt: p\n    checks:\n      - {name: bad, code: 'assert (('}\n")
    with pytest.raises(SyntaxError):
        load_exercises(f, "L")


def test_passing_run_keeps_needed_solution(course, win, tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "ROOT", tmp_path)  # learner work files go under tmp_path
    lesson, ex = next((l, x) for l in course.lessons for x in l.exercises if x.auto_checked)
    key = exercise_key(lesson, ex)
    win._on_link(QUrl(f"lumen:exercise?lesson={lesson.id}&id={ex.id}&status=needed_solution"))
    path = checker.work_file(lesson.id, lesson.week, ex.id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(re.findall(r"```python\n(.*?)```", ex.solution, re.S)), encoding="utf-8")
    win._on_link(QUrl(f"lumen:excheck?lesson={lesson.id}&id={ex.id}"))
    assert wait_for(lambda: not win._checking, 30000)
    assert win.db.latest_runs()[key]["passed"] == len(ex.checks)
    assert win.db.exercise_statuses()[key] == "needed_solution"


def test_checker_ignores_output_printed_after_the_checks(tmp_path):
    f = tmp_path / "late.py"
    f.write_text("import atexit\natexit.register(lambda: print('bye'))\nx = 1\n", encoding="utf-8")
    run = checker.run_checks(f, [{"name": "x is 1", "code": "assert student.x == 1"}])
    assert run["error"] is None, run["error"]
    assert run["passed"] == 1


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


def test_weak_topics_html(course):
    lid = "w01-00-welcome"
    html = views.weak_topics_html(course, {lid: ["quiz 1/3 right"]}, n_wrong=2)
    assert "quiz 1/3 right" in html and "Practise my mistakes (2 questions)" in html
    assert views.weak_topics_html(course, {}, 0) == ""
    assert views.weak_topics_html(course, {"missing": ["x"]}, 0) == ""  # lesson no longer exists
