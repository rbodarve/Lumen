from datetime import date

import pytest

from lumen.db import Database
from lumen.study import (
    Question,
    actual_week,
    expected_week,
    grade,
    normalize,
    pace_message,
    sm2,
    streak,
    study_days_between,
    week_quiz,
)


def q(t, answer, choices=("a", "b", "c", "d")):
    return Question(id="q", lesson_id="L", type=t, prompt="?", choices=list(choices), answer=answer)


def test_grading():
    assert grade(q("mcq", 1), 1) and not grade(q("mcq", 1), 0) and not grade(q("mcq", 1), None)
    assert grade(q("multi", [0, 2]), [2, 0]) and not grade(q("multi", [0, 2]), [0])
    assert grade(q("short", ["5", "5.0"]), " 5. ") and not grade(q("short", ["5"]), "6")
    assert normalize("  Hello   World! ") == "hello world"


def test_sm2_sequence():
    e, i, r = sm2(2.5, 0, 0, 4)
    assert (i, r) == (1, 1)
    e, i, r = sm2(e, i, r, 4)
    assert (i, r) == (6, 2)
    e2, i, r = sm2(e, i, r, 4)
    assert (i, r) == (round(6 * e), 3)
    e, i, r = sm2(e2, i, r, 1)  # forgot: back to 1 day, ease drops
    assert (i, r) == (1, 0) and e < e2
    assert sm2(1.3, 1, 0, 0)[0] == 1.3  # ease never below 1.3
    with pytest.raises(ValueError):
        sm2(2.5, 0, 0, 6)


def test_week_quiz_draws_from_every_lesson():
    qs = [Question(id=f"q{i}", lesson_id=f"L{i % 3}", type="mcq", prompt="", choices=["a"], answer=0) for i in range(12)]
    picked = week_quiz(qs, n=6, seed=1)
    assert len(picked) == 6 and {p.lesson_id for p in picked} == {"L0", "L1", "L2"}


def test_pace():
    mon = date(2026, 9, 21)  # a Monday
    assert study_days_between(mon, date(2026, 9, 27), 6) == 6  # Sunday is a rest day
    assert expected_week(mon, mon, 6, 13) == 1.0
    assert expected_week(mon, date(2026, 9, 28), 6, 13) == 2.0  # after 6 study days
    assert actual_week([["a", "b"], ["c", "d"]], {"a", "b", "c"}) == 2.5
    assert actual_week([["a"], []], {"a"}) == 2.0  # week 2 has no lessons yet
    assert pace_message(2.0, 2.0, 6) == "On pace."
    assert "behind" in pace_message(2.0, 1.5, 6) and "ahead" in pace_message(1.0, 2.0, 6)


def test_streak():
    d = date(2026, 9, 20)
    days = {date(2026, 9, 18), date(2026, 9, 19), d}
    assert streak(days, d) == 3
    assert streak(days - {d}, d) == 2  # today not logged yet still counts yesterday's run
    assert streak(set(), d) == 0


def test_sample_quiz_and_cards_load(course):
    lesson = course.lesson("w01-00-welcome")
    assert lesson.questions and lesson.cards
    assert all(c.lesson_id == lesson.id for c in lesson.cards)


def test_db_cards_quiz_time_settings():
    db = Database(":memory:")
    assert db.activate_cards({"L": ["L:c1", "L:c2"]}, "2026-09-20") == 2
    assert db.activate_cards({"L": ["L:c1"]}, "2026-09-21") == 0  # already tracked
    assert len(db.due_cards("2026-09-20")) == 2
    db.save_review("L:c1", 4, 2.5, 1, 1, "2026-09-21")
    assert [r["card_id"] for r in db.due_cards("2026-09-20")] == ["L:c2"]
    db.record_answer("L", "q1", False)
    db.record_answer("L", "q1", True)
    db.record_answer("L", "q2", False)
    assert db.quiz_accuracy_by_lesson() == {"L": (1, 2)}  # latest answer per question
    db.mark_started("L")
    db.add_study_time("2026-09-20", 700, "L")
    db.add_study_time("2026-09-20", 30)
    assert db.seconds_on("2026-09-20") == 730 and db.study_days() == {"2026-09-20": 730}
    db.set_setting("start_date", "2026-09-21")
    assert db.get_setting("start_date") == "2026-09-21" and db.get_setting("x", "d") == "d"


def test_pace_plan_length_stretches_the_course():
    mon = date(2026, 9, 21)
    after_12_days = date(2026, 10, 5)  # two 6-day study weeks done
    assert expected_week(mon, after_12_days, 6, 13, 13) == 3.0
    assert expected_week(mon, after_12_days, 6, 26, 13) == 2.0  # twice the weeks: half the speed
