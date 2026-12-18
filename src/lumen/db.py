"""SQLite storage for personal study data (data/<curriculum>/lumen.db). No Qt here (testable).

Migrations are numbered; PRAGMA user_version records how many have been applied.
Never edit an old migration: add a new one.
"""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

MIGRATIONS = [
    # 1: A1 foundations (+ tables used in A2/A3, created now so the schema stays stable)
    # IF NOT EXISTS everywhere: executescript() commits DDL as it goes, separately from the PRAGMA
    # user_version bump below, so a migration interrupted in between must be safe to retry.
    """
    CREATE TABLE IF NOT EXISTS lesson_progress (
        lesson_id TEXT PRIMARY KEY,
        status TEXT NOT NULL CHECK (status IN ('started', 'completed')),
        started_at TEXT, completed_at TEXT, seconds_spent INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS lesson_verified (lesson_id TEXT PRIMARY KEY, verified_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, body TEXT NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS bookmarks (lesson_id TEXT PRIMARY KEY, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS error_reports (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, body TEXT NOT NULL,
        created_at TEXT NOT NULL, resolved_at TEXT);
    CREATE TABLE IF NOT EXISTS quiz_attempts (id INTEGER PRIMARY KEY, lesson_id TEXT NOT NULL, question_id TEXT NOT NULL,
        correct INTEGER NOT NULL, answered_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS cards (card_id TEXT PRIMARY KEY, lesson_id TEXT NOT NULL, ease REAL NOT NULL DEFAULT 2.5,
        interval_days INTEGER NOT NULL DEFAULT 0, repetitions INTEGER NOT NULL DEFAULT 0, due_on TEXT);
    CREATE TABLE IF NOT EXISTS card_reviews (id INTEGER PRIMARY KEY, card_id TEXT NOT NULL, grade INTEGER NOT NULL,
        reviewed_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS study_log (day TEXT PRIMARY KEY, seconds INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
    """,
    # 2: A3 one note per lesson
    """
    CREATE UNIQUE INDEX IF NOT EXISTS notes_one_per_lesson ON notes(lesson_id);
    """,
    # 3: exercise tracking + auto-check runs
    """
    CREATE TABLE IF NOT EXISTS exercise_progress (exercise_key TEXT PRIMARY KEY, lesson_id TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('done', 'needed_solution')), updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS exercise_runs (id INTEGER PRIMARY KEY, exercise_key TEXT NOT NULL, lesson_id TEXT NOT NULL,
        passed INTEGER NOT NULL, total INTEGER NOT NULL, details TEXT NOT NULL, ran_at TEXT NOT NULL);
    """,
    # 4: indexes for the "latest row per item" queries (these tables only grow)
    """
    CREATE INDEX IF NOT EXISTS quiz_attempts_latest ON quiz_attempts(lesson_id, question_id, id);
    CREATE INDEX IF NOT EXISTS card_reviews_latest ON card_reviews(card_id, id);
    CREATE INDEX IF NOT EXISTS exercise_runs_latest ON exercise_runs(exercise_key, id);
    """,
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def local_date(ts: str) -> str:
    """The learner's calendar date of a stored UTC timestamp."""
    return datetime.fromisoformat(ts).astimezone().date().isoformat()


def connect(path: Path | str) -> sqlite3.Connection:
    """Open a SQLite file, creating its folder first (":memory:" opens an in-memory database)."""
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(path))


class Database:
    def __init__(self, path: Path | str):
        self.conn = connect(path)
        self.conn.row_factory = sqlite3.Row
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

    def seconds_by_lesson(self) -> dict[str, int]:
        """lesson_id -> seconds studied with that lesson open (lessons with no time are left out)."""
        return dict(self.conn.execute("SELECT lesson_id, seconds_spent FROM lesson_progress WHERE seconds_spent > 0"))

    def last_completed(self) -> sqlite3.Row | None:
        return self.conn.execute("SELECT lesson_id, completed_at FROM lesson_progress WHERE status='completed' "
                                 "ORDER BY completed_at DESC LIMIT 1").fetchone()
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

    def quiz_accuracy_by_lesson(self, keep: set[tuple[str, str]] | None = None) -> dict[str, tuple[int, int]]:
        """lesson_id -> (correct, total) using each question's most recent answer.
        keep: only these (lesson_id, question_id) pairs, so removed questions stop counting."""
        out: dict[str, tuple[int, int]] = {}
        for lid, qid, ok in self.conn.execute(
                "SELECT lesson_id, question_id, correct FROM quiz_attempts a WHERE id = ("
                " SELECT MAX(id) FROM quiz_attempts b WHERE b.lesson_id = a.lesson_id AND b.question_id = a.question_id)"):
            if keep is None or (lid, qid) in keep:
                c, t = out.get(lid, (0, 0))
                out[lid] = (c + ok, t + 1)
        return out

    def wrong_questions(self) -> list[tuple[str, str]]:
        """(lesson_id, question_id) pairs whose most recent answer was wrong."""
        return [(r[0], r[1]) for r in self.conn.execute(
            "SELECT lesson_id, question_id FROM quiz_attempts a WHERE correct = 0 AND id = ("
            " SELECT MAX(id) FROM quiz_attempts b WHERE b.lesson_id = a.lesson_id AND b.question_id = a.question_id)"
            " ORDER BY lesson_id, question_id")]

    # --- exercises ---
    def set_exercise_status(self, key: str, lesson_id: str, status: str | None) -> None:
        with self.conn:
            if status is None:
                self.conn.execute("DELETE FROM exercise_progress WHERE exercise_key=?", (key,))
            else:
                self.conn.execute("INSERT OR REPLACE INTO exercise_progress VALUES (?, ?, ?, ?)", (key, lesson_id, status, now()))

    def exercise_statuses(self) -> dict[str, str]:
        return {r[0]: r[1] for r in self.conn.execute("SELECT exercise_key, status FROM exercise_progress")}

    def exercise_stats_by_lesson(self, keep: set[str] | None = None) -> dict[str, tuple[int, int]]:
        """lesson_id -> (needed_solution, attempted). keep: only these exercise keys."""
        out: dict[str, tuple[int, int]] = {}
        for key, lid, status in self.conn.execute("SELECT exercise_key, lesson_id, status FROM exercise_progress"):
            if keep is None or key in keep:
                n, t = out.get(lid, (0, 0))
                out[lid] = (n + (status == "needed_solution"), t + 1)
        return out

    def record_run(self, key: str, lesson_id: str, passed: int, total: int, details: str) -> None:
        with self.conn:
            self.conn.execute("INSERT INTO exercise_runs (exercise_key, lesson_id, passed, total, details, ran_at) "
                              "VALUES (?, ?, ?, ?, ?, ?)", (key, lesson_id, passed, total, details, now()))

    def latest_runs(self) -> dict[str, sqlite3.Row]:
        rows = self.conn.execute("SELECT * FROM exercise_runs a WHERE id = (SELECT MAX(id) FROM exercise_runs b "
                                 "WHERE b.exercise_key = a.exercise_key)")
        return {r["exercise_key"]: r for r in rows}

    def card_lapses_by_lesson(self) -> dict[str, tuple[int, int]]:
        """lesson_id -> (cards whose latest review was 'again', cards reviewed at least once)."""
        rows = self.conn.execute(
            "SELECT c.lesson_id, SUM(r.grade < 3), COUNT(*) FROM cards c JOIN card_reviews r ON r.card_id = c.card_id "
            "WHERE r.id = (SELECT MAX(id) FROM card_reviews x WHERE x.card_id = c.card_id) GROUP BY c.lesson_id")
        return {r[0]: (int(r[1]), int(r[2])) for r in rows}

    # --- flashcards (SM-2 state; scheduling maths lives in study.py) ---
    def activate_cards(self, keys_by_lesson: dict[str, list[str]], today: str) -> int:
        """Add cards of the given lessons that aren't tracked yet; they're due today. Returns how many were added."""
        rows = [(k, lesson_id, today) for lesson_id, keys in keys_by_lesson.items() for k in keys]
        before = self.conn.total_changes
        with self.conn:
            self.conn.executemany("INSERT OR IGNORE INTO cards (card_id, lesson_id, due_on) VALUES (?, ?, ?)", rows)
        return self.conn.total_changes - before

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
        where = " AND ".join("body LIKE ? ESCAPE '\\'" for _ in words)  # escaped so % and _ match literally
        esc = [w.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") for w in words]
        return list(self.conn.execute(f"SELECT * FROM notes WHERE {where}", [f"%{w}%" for w in esc]))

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
        out = connect(dest)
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
