"""Tests for the fixes and additions from the Phase A review."""
from datetime import date

from lumen import paths, views
from lumen.content import load_course, load_exercises


def test_sample_exercises_load_and_render():
    course = load_course(paths.CONTENT)
    lesson = course.lesson("w01-00-welcome")
    assert [x.id for x in lesson.exercises] == ["e1", "e2"]
    assert lesson.exercises[1].minutes == 10 and len(lesson.exercises[1].hints) == 2
    html = views.lesson_page(course, lesson, completed=False, verified=False)
    assert "<h2 id='exercises'>Exercises</h2>" in html
    assert html.count("<details class='hint'>") == 4 and html.count("<details class='solution'>") == 2


def test_exercise_duplicate_ids_rejected(tmp_path):
    f = tmp_path / "01-x.exercises.yaml"
    f.write_text("exercises:\n  - {id: a, prompt: p}\n  - {id: a, prompt: q}\n")
    try:
        load_exercises(f, "L")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_weak_topics_threshold():
    course = load_course(paths.CONTENT)
    lid = "w01-00-welcome"
    assert views.weak_topics_html(course, {lid: (2, 3)}) != ""      # 67% -> weak
    assert views.weak_topics_html(course, {lid: (3, 3)}) == ""      # 100% -> fine
    assert views.weak_topics_html(course, {lid: (0, 2)}) == ""      # too few answers to judge
    assert views.weak_topics_html(course, {"missing": (0, 5)}) == ""  # lesson no longer exists


def test_links_encode_plus_and_ampersand():
    assert views._q("a+b&c d") == "a%2Bb%26c%20d"


def test_exercises_are_searchable(tmp_path):
    from lumen.search import SearchIndex
    course = load_course(paths.CONTENT)
    idx = SearchIndex(tmp_path / "s.db")
    idx.index_course(course)
    assert any(h["kind"] == "exercise" for h in idx.search("greeting"))
