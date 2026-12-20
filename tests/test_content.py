from pathlib import Path

import pytest

from lumen import views
from lumen.content import load_exercises, load_lesson, split_front_matter


def test_curriculum_loads_13_weeks(course):
    assert [w.number for w in course.weeks] == list(range(1, 14))


def test_every_curriculum_id_exists_in_resources(course):
    assert [p for p in course.problems if "unknown resource id" in p] == []


def test_core_sets_fit_budget(course):
    for w in course.weeks[:12]:
        assert 4.5 <= sum(c.est_hours for c in w.core) <= 7.0, w.number


def test_lessons_have_no_problems(course):
    assert course.problems == []


def test_front_matter_split():
    meta, body = split_front_matter("---\nid: x\ntitle: T\n---\n\n# Hello\n")
    assert meta == {"id": "x", "title": "T"} and body.startswith("# Hello")


def test_lesson_missing_fields_raises(tmp_path: Path):
    f = tmp_path / "01-bad.md"
    f.write_text("---\ntitle: no id\n---\nbody\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_lesson(f)


def test_unknown_week_is_none(course):
    assert course.week(course.weeks[0].number) is course.weeks[0]
    assert course.week(999) is None


def test_sample_exercises_load_and_render(course):
    lesson = course.lesson("w01-00-welcome")
    exs = lesson.exercises
    assert any(x.auto_checked for x in exs) and not all(x.auto_checked for x in exs)  # the sample shows both kinds
    html = views.lesson_page(course, lesson, completed=False, verified=False)
    assert "<h2 id='exercises'>Exercises</h2>" in html
    assert html.count("<details class='hint'>") == sum(len(x.hints) for x in exs)
    assert html.count("<details class='solution'>") == sum(1 for x in exs if x.solution)
    assert html.count("status=done") == len(exs) and "lumen:exfile?" in html  # tracking buttons + create-file


def test_exercise_duplicate_ids_rejected(tmp_path):
    f = tmp_path / "01-x.exercises.yaml"
    f.write_text("exercises:\n  - {id: a, prompt: p}\n  - {id: a, prompt: q}\n")
    try:
        load_exercises(f, "L")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
