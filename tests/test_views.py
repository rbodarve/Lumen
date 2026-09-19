from lumen import paths, views
from lumen.content import load_course


def test_sample_lesson_page_renders_sources_and_math():
    course = load_course(paths.CONTENT)
    lesson = course.lesson("w01-00-welcome")
    assert lesson is not None
    html = views.lesson_page(course, lesson, completed=False, verified=False)
    assert "Think Python, 3rd edition" in html
    assert 'class="math display"' in html
    assert 'class="highlight"' in html


def test_week_page_lists_core_and_marks_dated_and_online():
    course = load_course(paths.CONTENT)
    html = views.week_page(course, course.weeks[7], completed_ids=set())  # week 8
    assert "Core resources" in html and "Optional" in html
    assert "dated: concepts only" in html


def test_welcome_page_counts_lessons():
    course = load_course(paths.CONTENT)
    html = views.welcome_page(course, completed_ids={"w01-00-welcome"})
    assert f"Lessons completed: 1 of {len(course.lessons)}" in html
