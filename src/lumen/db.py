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
    # 2: A3 one note per lesson
    """
    CREATE UNIQUE INDEX notes_one_per_lesson ON notes(lesson_id);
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

    # --- quizzes ---
    def record_answer(self, lesson_id: str, question_id: str, correct: bool) -> None:
        with self.conn:
            self.conn.execute("INSERT INTO quiz_attempts (lesson_id, question_id, correct, answered_at) VALUES (?, ?, ?, ?)",
                              (lesson_id, question_id, int(correct), now()))

    def quiz_accuracy_by_lesson(self) -> dict[str, tuple[int, int]]:
        """lesson_id -> (correct, total) using each question's most recent answer."""
        rows = self.conn.execute(
            "SELECT lesson_id, SUM(correct), COUNT(*) FROM ("
            "  SELECT lesson_id, question_id, correct FROM quiz_attempts a WHERE id = ("
            "    SELECT MAX(id) FROM quiz_attempts b WHERE b.lesson_id = a.lesson_id AND b.question_id = a.question_id))"
            " GROUP BY lesson_id")
        return {r[0]: (int(r[1]), int(r[2])) for r in rows}

    # --- flashcards (SM-2 state; scheduling maths lives in study.py) ---
    def activate_cards(self, keys_by_lesson: dict[str, list[str]], today: str) -> int:
        """Add cards of the given lessons that aren't tracked yet; they're due today. Returns how many were added."""
        added = 0
        with self.conn:
            for lesson_id, keys in keys_by_lesson.items():
                for k in keys:
                    cur = self.conn.execute("INSERT OR IGNORE INTO cards (card_id, lesson_id, due_on) VALUES (?, ?, ?)",
                                            (k, lesson_id, today))
                    added += cur.rowcount
        return added

    def due_cards(self, today: str) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM cards WHERE due_on <= ? ORDER BY due_on, card_id", (today,)))

    def card_state(self, card_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM cards WHERE card_id=?", (card_id,)).fetchone()

    def save_review(self, card_id: str, quality: int, ease: float, interval: int, reps: int, due_on: str) -> None:
        with self.conn:
            self.conn.execute("UPDATE cards SET ease=?, interval_days=?, repetitions=?, due_on=? WHERE card_id=?",
                              (ease, interval, reps, due_on, card_id))
            self.conn.execute("INSERT INTO card_reviews (card_id, grade, reviewed_at) VALUES (?, ?, ?)", (card_id, quality, now()))

    # --- study time ---
    def add_study_time(self, day: str, seconds: int, lesson_id: str | None = None) -> None:
        with self.conn:
            self.conn.execute("INSERT INTO study_log (day, seconds) VALUES (?, ?) "
                              "ON CONFLICT(day) DO UPDATE SET seconds = seconds + excluded.seconds", (day, seconds))
            if lesson_id:
                self.conn.execute("UPDATE lesson_progress SET seconds_spent = seconds_spent + ? WHERE lesson_id=?", (seconds, lesson_id))

    def study_days(self, min_seconds: int = 600) -> dict[str, int]:
        return {r[0]: r[1] for r in self.conn.execute("SELECT day, seconds FROM study_log WHERE seconds >= ?", (min_seconds,))}

    def seconds_since(self, day: str) -> int:
        """Total study seconds from this day (inclusive) until today."""
        r = self.conn.execute("SELECT COALESCE(SUM(seconds), 0) FROM study_log WHERE day >= ?", (day,)).fetchone()
        return int(r[0])

    def total_seconds(self) -> int:
        return int(self.conn.execute("SELECT COALESCE(SUM(seconds), 0) FROM study_log").fetchone()[0])

    def seconds_on(self, day: str) -> int:
        r = self.conn.execute("SELECT seconds FROM study_log WHERE day=?", (day,)).fetchone()
        return int(r[0]) if r else 0

    # --- notes and bookmarks ---
    def get_note(self, lesson_id: str) -> str:
        r = self.conn.execute("SELECT body FROM notes WHERE lesson_id=?", (lesson_id,)).fetchone()
        return r[0] if r else ""

    def set_note(self, lesson_id: str, body: str) -> None:
        with self.conn:
            if body.strip():
                self.conn.execute("INSERT INTO notes (lesson_id, body, created_at, updated_at) VALUES (?, ?, ?, ?) "
                                  "ON CONFLICT(lesson_id) DO UPDATE SET body=excluded.body, updated_at=excluded.updated_at",
                                  (lesson_id, body, now(), now()))
            else:
                self.conn.execute("DELETE FROM notes WHERE lesson_id=?", (lesson_id,))

    def all_notes(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM notes ORDER BY updated_at DESC"))

    def search_notes(self, words: list[str]) -> list[sqlite3.Row]:
        if not words:
            return []
        where = " AND ".join("body LIKE ?" for _ in words)
        return list(self.conn.execute(f"SELECT * FROM notes WHERE {where}", [f"%{w}%" for w in words]))

    def toggle_bookmark(self, lesson_id: str) -> bool:
        with self.conn:
            if self.conn.execute("SELECT 1 FROM bookmarks WHERE lesson_id=?", (lesson_id,)).fetchone():
                self.conn.execute("DELETE FROM bookmarks WHERE lesson_id=?", (lesson_id,))
                return False
            self.conn.execute("INSERT INTO bookmarks VALUES (?, ?)", (lesson_id, now()))
            return True

    def bookmarked_ids(self) -> list[str]:
        return [r[0] for r in self.conn.execute("SELECT lesson_id FROM bookmarks ORDER BY created_at DESC")]

    def resolve_error_report(self, report_id: int) -> None:
        with self.conn:
            self.conn.execute("UPDATE error_reports SET resolved_at=? WHERE id=?", (now(), report_id))

    # --- backup (personal copy on this disk only) ---
    def backup_to(self, dest: Path | str) -> None:
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        out = sqlite3.connect(str(dest))
        with out:
            self.conn.backup(out)
        out.close()

    # --- settings ---
    def get_setting(self, key: str, default: str | None = None) -> str | None:
        r = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r[0] if r else default

    def set_setting(self, key: str, value: str) -> None:
        with self.conn:
            self.conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
