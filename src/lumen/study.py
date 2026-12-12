"""Study logic with no Qt: quiz grading, SM-2 flashcard scheduling, pace and streaks (all testable)."""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from datetime import date, timedelta


# ---------------- quizzes ----------------
@dataclass
class Question:
    id: str            # unique within the lesson
    lesson_id: str
    type: str          # "mcq" (one answer) | "multi" (all that apply) | "short" (typed answer)
    prompt: str
    choices: list[str]
    answer: object     # mcq: int index; multi: list[int]; short: list[str] accepted answers
    explain: str = ""
    source: dict | None = None

    @property
    def key(self) -> str:
        return f"{self.lesson_id}:{self.id}"


def normalize(s: str) -> str:
    s = re.sub(r"\s+", " ", str(s).strip().lower())
    return s.rstrip(".!?;:,").strip()


def grade(q: Question, response) -> bool:
    if q.type == "mcq":
        return response is not None and int(response) == int(q.answer)
    if q.type == "multi":
        return set(int(x) for x in (response or [])) == set(int(x) for x in q.answer)
    if q.type == "short":
        accepted = q.answer if isinstance(q.answer, list) else [q.answer]
        return normalize(response or "") in {normalize(a) for a in accepted}
    raise ValueError(f"unknown question type {q.type!r}")


def week_quiz(questions: list[Question], n: int = 15, seed: int | None = None) -> list[Question]:
    """A mixed quiz drawing evenly from the week's lessons."""
    rng = random.Random(seed)
    by_lesson: dict[str, list[Question]] = {}
    for q in questions:
        by_lesson.setdefault(q.lesson_id, []).append(q)
    for qs in by_lesson.values():
        rng.shuffle(qs)
    picked: list[Question] = []
    while len(picked) < n and any(by_lesson.values()):
        for lid in list(by_lesson):
            if by_lesson[lid] and len(picked) < n:
                picked.append(by_lesson[lid].pop())
    rng.shuffle(picked)
    return picked


# ---------------- flashcards (SM-2) ----------------
@dataclass
class Card:
    id: str
    lesson_id: str
    front: str
    back: str

    @property
    def key(self) -> str:
        return f"{self.lesson_id}:{self.id}"


GRADES = {"again": 1, "hard": 3, "good": 4, "easy": 5}  # the four review buttons -> SM-2 quality 0..5


def sm2(ease: float, interval: int, reps: int, quality: int) -> tuple[float, int, int]:
    """Classic SuperMemo-2. Returns (ease, interval_days, repetitions)."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be 0..5")
    if quality < 3:
        reps, interval = 0, 1
    else:
        reps += 1
        interval = 1 if reps == 1 else 6 if reps == 2 else max(1, round(interval * ease))
    ease = max(1.3, ease + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    return round(ease, 3), interval, reps


# ---------------- weak topics ----------------
QUIZ_MIN, QUIZ_BELOW = 3, 0.70     # >= 3 questions answered and < 70% right (latest answers)
CARDS_MIN, CARDS_LAPSED = 3, 1 / 3  # >= 3 cards reviewed and >= a third last graded "again"
EX_MIN, EX_NEEDED = 2, 0.5          # >= 2 exercises attempted and needed the solution for >= half


def weak_lessons(quiz: dict[str, tuple[int, int]], cards: dict[str, tuple[int, int]],
                 exercises: dict[str, tuple[int, int]]) -> dict[str, list[str]]:
    """lesson_id -> reasons it looks weak, combining quizzes, flashcards and exercises."""
    out: dict[str, list[str]] = {}
    for lid, (right, total) in quiz.items():
        if total >= QUIZ_MIN and right / total < QUIZ_BELOW:
            out.setdefault(lid, []).append(f"quiz {right}/{total} right")
    for lid, (lapsed, reviewed) in cards.items():
        if reviewed >= CARDS_MIN and lapsed / reviewed >= CARDS_LAPSED:
            out.setdefault(lid, []).append(f"{lapsed} of {reviewed} flashcards last marked 'again'")
    for lid, (needed, attempted) in exercises.items():
        if attempted >= EX_MIN and needed / attempted >= EX_NEEDED:
            out.setdefault(lid, []).append(f"needed the solution in {needed} of {attempted} exercises")
    return out


# ---------------- pace and streaks ----------------
def study_days_between(start: date, end: date, days_per_week: int) -> int:
    """Count study days from start up to and including end, assuming the last (7 - days_per_week) weekdays are rest days."""
    if end < start:
        return 0
    rest = set(range(days_per_week, 7))  # 0=Mon .. 6=Sun; days_per_week=6 -> Sunday off
    return sum(1 for i in range((end - start).days + 1) if (start + timedelta(days=i)).weekday() not in rest)


def expected_week(start: date, today: date, days_per_week: int, total_weeks: int, course_weeks: int | None = None) -> float:
    """Where you'd be in the course (fractional course week, 1-based) if you kept exactly to the pace.
    A plan of total_weeks spreads the course's course_weeks evenly (26 for a 13-week course = half speed)."""
    course_weeks = course_weeks or total_weeks
    done_days = study_days_between(start, today - timedelta(days=1), days_per_week)
    return min(course_weeks + 0.999, 1 + done_days / days_per_week * course_weeks / total_weeks)


def actual_week(week_lessons: list[list[str]], completed: set[str]) -> float:
    """Fractional position: full weeks completed + fraction of the current week's lessons done."""
    pos = 1.0
    for lessons in week_lessons:
        if not lessons:
            break  # lessons not written yet: can't measure further
        frac = sum(1 for l in lessons if l in completed) / len(lessons)
        if frac < 1:
            return pos + frac
        pos += 1
    return pos


def pace_message(expected: float, actual: float, days_per_week: float) -> str:
    diff_days = round((actual - expected) * days_per_week)
    if abs(diff_days) <= 1:
        return "On pace."
    return f"{abs(diff_days)} study days {'ahead of' if diff_days > 0 else 'behind'} pace."


def streak(days_studied: set[date], today: date) -> int:
    """Consecutive days (ending today, or yesterday if today isn't logged yet) with study time."""
    d = today if today in days_studied else today - timedelta(days=1)
    n = 0
    while d in days_studied:
        n += 1
        d -= timedelta(days=1)
    return n


def progress_line(total: int, done: int, last_lesson: str | None, last_day: str | None) -> str:
    """The small line under a curriculum tile. last_day is the date of last_lesson, else the last study day."""
    pct = 100 * done // total if total else 0  # floor: 100% only when every lesson is done
    if last_lesson:
        when = f"last done: {last_lesson} ({last_day})"
    elif last_day:
        when = f"last studied {last_day}"
    else:
        when = "not started"
    return f"{pct}% finished · {when}"
