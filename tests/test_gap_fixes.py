"""Tests for the second gap check: progress bars, page links from sources, quiz source links, study time, backup."""
import os

from lumen import backup, paths, views
from lumen.content import load_course
from lumen.db import Database


def test_bar_html():
    assert "width:40%" in views.bar_html(2, 5) and "2 of 5 (40%)" in views.bar_html(2, 5)
    assert "width:0%" in views.bar_html(0, 0)


def test_lesson_source_links_open_at_page():
    course = load_course(paths.CONTENT)
    html = views.lesson_page(course, course.lesson("w01-00-welcome"), False, False)
    if (paths.ROOT / "library/python-docs/python-3.12-tutorial.pdf").exists():  # library is git-ignored
        assert "lumen:open?id=python-tutorial-312&page=13" in html and "open p. 13" in html
    assert views.open_link(course, "web-khan-calculus") == ""  # online-only: nothing to open
    assert views.open_link(course, "no-such-id") == ""


def test_week_and_home_pages_show_bars():
    course = load_course(paths.CONTENT)
    assert "class='bar'" in views.week_page(course, course.weeks[0], set())
    stats = {"minutes_today": 5, "minutes_week": 75, "minutes_total": 600, "streak": 1, "cards_due": 0, "pace": "On pace.",
             "actual_week": 1, "expected_week": 1, "start": "2026-09-19", "total_weeks": 13, "days_per_week": 6}
    home = views.welcome_page(course, set(), stats)
    assert "class='bar'" in home and "this week 1 h 15 min" in home and "in total 10 h 00 min" in home


def test_study_time_sums():
    db = Database(":memory:")
    db.add_study_time("2026-09-14", 600)
    db.add_study_time("2026-09-19", 300)
    db.add_study_time("2026-09-21", 120)
    assert db.seconds_since("2026-09-19") == 420 and db.total_seconds() == 1020


def test_backup_includes_content_notes_and_reports(tmp_path):
    course = load_course(paths.CONTENT)
    db = Database(tmp_path / "l.db")
    db.set_note("w01-00-welcome", "my note")
    db.add_error_report("w01-00-welcome", "hint 2 is confusing")
    files = backup.make_backup(db, course, paths.CONTENT, tmp_path / "backups", stamp="T")
    assert files["database"].exists() and "my note" in files["notes"].read_text()
    rep = files["reports"].read_text()
    assert "hint 2 is confusing" in rep and "w01-00-welcome" in rep
    assert (files["content"] / "curriculum.yaml").exists() and (files["content"] / "week-01" / "00-welcome.md").exists()


def test_list_reports_cli(tmp_path, capsys):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from lumen import qtenv
    qtenv.configure()
    from lumen.ui.main_window import run
    db = Database(tmp_path / "l.db")
    db.add_error_report("w01-00-welcome", "formula typo")
    db.close()
    assert run(["--list-reports", "--db", str(tmp_path / "l.db")]) == 0
    out = capsys.readouterr().out
    assert "Open problem reports (1)" in out and "formula typo" in out
