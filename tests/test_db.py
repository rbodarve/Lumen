from datetime import datetime, timedelta, timezone

import pytest

from lumen import backup, views
from lumen.db import MIGRATIONS, Database


def test_fresh_database_is_fully_migrated(tmp_path):
    db = Database(tmp_path / "t.db")
    assert db.version == len(MIGRATIONS)
    db.close()
    db = Database(tmp_path / "t.db")  # reopening must not re-run migrations
    assert db.version == len(MIGRATIONS)


def test_complete_and_uncomplete():
    db = Database(":memory:")
    db.mark_started("w01-01")
    assert db.completed_ids() == set()
    db.set_completed("w01-01")
    assert db.completed_ids() == {"w01-01"}
    db.set_completed("w01-01", False)
    assert db.completed_ids() == set()


def test_verified_and_error_reports():
    db = Database(":memory:")
    db.set_verified("w01-01")
    assert db.verified_ids() == {"w01-01"}
    db.set_verified("w01-01", False)
    assert db.verified_ids() == set()
    rid = db.add_error_report("w01-01", "  formula looks wrong  ")
    rows = db.open_error_reports()
    assert rows[0]["id"] == rid and rows[0]["body"] == "formula looks wrong"


def test_study_time_sums():
    db = Database(":memory:")
    db.add_study_time("2026-09-14", 600)
    db.add_study_time("2026-09-19", 300)
    db.add_study_time("2026-09-21", 120)
    assert db.seconds_since("2026-09-19") == 420 and db.total_seconds() == 1020


def test_note_search_treats_underscore_literally(tmp_path):
    db = Database(tmp_path / "t.db")
    db.set_note("L", "uses learning-rate")
    assert db.search_notes(["learning_rate"]) == []
    db.set_note("M", "uses learning_rate and 100%")
    assert [r["lesson_id"] for r in db.search_notes(["learning_rate"])] == ["M"]


def test_report_date_is_the_local_date(course, tmp_path):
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
    assert f"report #{rid}, {local}" in backup.reports_markdown(db, course)
    assert local in views.reports_page(course, db.open_error_reports())
