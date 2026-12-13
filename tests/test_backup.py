from lumen import backup, paths
from lumen.db import Database

"""Backups and the problem-report CLI."""


def test_backup_includes_content_notes_and_reports(course, tmp_path):
    db = Database(tmp_path / "l.db")
    db.set_note("w01-00-welcome", "my note")
    db.add_error_report("w01-00-welcome", "hint 2 is confusing")
    files = backup.make_backup(db, course, paths.CONTENT, tmp_path / "backups", stamp="T")
    assert files["database"].exists() and "my note" in files["notes"].read_text()
    rep = files["reports"].read_text()
    assert "hint 2 is confusing" in rep and "w01-00-welcome" in rep
    assert (files["content"] / "curriculum.yaml").exists() and (files["content"] / "week-01" / "00-welcome.md").exists()


def test_list_reports_cli(tmp_path, capsys):
    from lumen.ui.main_window import run
    db = Database(tmp_path / "l.db")
    db.add_error_report("w01-00-welcome", "formula typo")
    db.close()
    assert run(["--list-reports", "--db", str(tmp_path / "l.db")]) == 0
    out = capsys.readouterr().out
    assert "Open problem reports (1)" in out and "formula typo" in out
