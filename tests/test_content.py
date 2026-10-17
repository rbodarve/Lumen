from pathlib import Path

import pytest

from lumen import paths
from lumen.content import load_course, load_lesson, split_front_matter


@pytest.fixture(scope="module")
def course():
    return load_course(paths.CONTENT)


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
