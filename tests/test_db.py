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
