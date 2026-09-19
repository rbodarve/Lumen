"""SQLite storage for personal study data (data/lumen.db). No Qt here (testable).

Migrations are numbered; PRAGMA user_version records how many have been applied.
Never edit an old migration: add a new one.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

MIGRATIONS = [
    # 1: A1 foundations (+ tables used in A2/A3, created now so the schema stays stable)
    """
    CREATE TABLE lesson_progress (
        lesson_id TEXT PRIMARY KEY,
        status TEXT NOT NULL CHECK (status IN ('started', 'completed')),
        started_at TEXT, completed_at TEXT, seconds_spent INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE lesson_verified (lesson_id TEXT PRIMARY KEY, verified_at TEXT NOT NULL);
    CREATE TABLE notes (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, body TEXT NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE bookmarks (lesson_id TEXT PRIMARY KEY, created_at TEXT NOT NULL);
    CREATE TABLE error_reports (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, body TEXT NOT NULL,
        created_at TEXT NOT NULL, resolved_at TEXT);
    CREATE TABLE quiz_attempts (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, question_id TEXT NOT NULL,
        correct INTEGER NOT NULL, answered_at TEXT NOT NULL);
    CREATE TABLE cards (card_id TEXT PRIMARY KEY, lesson_id TEXT NOT NULL, ease REAL NOT NULL DEFAULT 2.5,
        interval_days INTEGER NOT NULL DEFAULT 0, repetitions INTEGER NOT NULL DEFAULT 0, due_on TEXT);
    CREATE TABLE card_reviews (id INTEGER PRIMARY KEY, card_id TEXT NOT NULL, grade INTEGER NOT NULL,
        reviewed_at TEXT NOT NULL);
    CREATE TABLE study_log (day TEXT PRIMARY KEY, seconds INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT);
    """,
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, path: Path | str):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.migrate()

    @property
    def version(self) -> int:
        return self.conn.execute("PRAGMA user_version").fetchone()[0]

    def migrate(self) -> None:
        for n in range(self.version, len(MIGRATIONS)):
            with self.conn:
                self.conn.executescript(MIGRATIONS[n])
                self.conn.execute(f"PRAGMA user_version = {n + 1}")

    def close(self) -> None:
        self.conn.close()

    # --- lesson progress ---
    def mark_started(self, lesson_id: str) -> None:
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO lesson_progress (lesson_id, status, started_at) VALUES (?, 'started', ?)",
                              (lesson_id, now()))

    def set_completed(self, lesson_id: str, done: bool = True) -> None:
        with self.conn:
            if done:
                self.conn.execute(
                    "INSERT INTO lesson_progress (lesson_id, status, started_at, completed_at) VALUES (?, 'completed', ?, ?) "
                    "ON CONFLICT(lesson_id) DO UPDATE SET status='completed', completed_at=excluded.completed_at",
                    (lesson_id, now(), now()))
            else:
                self.conn.execute("UPDATE lesson_progress SET status='started', completed_at=NULL WHERE lesson_id=?", (lesson_id,))

    def completed_ids(self) -> set[str]:
        return {r[0] for r in self.conn.execute("SELECT lesson_id FROM lesson_progress WHERE status='completed'")}

    # --- verification ("I checked this lesson against its sources") ---
    def set_verified(self, lesson_id: str, verified: bool = True) -> None:
        with self.conn:
            if verified:
                self.conn.execute("INSERT OR REPLACE INTO lesson_verified VALUES (?, ?)", (lesson_id, now()))
            else:
                self.conn.execute("DELETE FROM lesson_verified WHERE lesson_id=?", (lesson_id,))

    def verified_ids(self) -> set[str]:
        return {r[0] for r in self.conn.execute("SELECT lesson_id FROM lesson_verified")}

    # --- error reports ("this looks wrong") ---
    def add_error_report(self, lesson_id: str, body: str) -> int:
        with self.conn:
            cur = self.conn.execute("INSERT INTO error_reports (lesson_id, body, created_at) VALUES (?, ?, ?)",
                                    (lesson_id, body.strip(), now()))
        return int(cur.lastrowid)

    def open_error_reports(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM error_reports WHERE resolved_at IS NULL ORDER BY id"))
