
import pytest

from lumen import paths, views
from lumen.content import list_curricula, load_course


def test_sample_lesson_page_renders_sources_and_math(course):
    lesson = course.lesson("w01-00-welcome")
    assert lesson is not None
    html = views.lesson_page(course, lesson, completed=False, verified=False)
    assert "Think Python, 3rd edition" in html
    assert 'class="math display"' in html
    assert 'class="highlight"' in html


def test_week_page_lists_core_and_marks_dated_and_online(course):
    html = views.week_page(course, course.weeks[7], completed_ids=set())  # week 8
    assert "Core resources" in html and "Optional" in html
    assert "dated: concepts only" in html


def test_welcome_page_counts_lessons(course):
    html = views.welcome_page(course, completed_ids={"w01-00-welcome"})
    assert f"Lessons completed: 1 of {len(course.lessons)}" in html


def test_week_page_links_its_lessons(course):
    from lumen import views
    html = views.week_page(course, course.weeks[0], set())
    assert f"lumen:lesson?id={course.weeks[0].lessons[0].id}" in html


def test_progress_bar_rounds_down():
    from lumen import views
    assert "(99%)" in views.bar_html(199, 200)


def test_bar_html():
    assert "width:40%" in views.bar_html(2, 5) and "2 of 5 (40%)" in views.bar_html(2, 5)
    assert "width:0%" in views.bar_html(0, 0)


def test_lesson_source_links_open_at_page(course):
    html = views.lesson_page(course, course.lesson("w01-00-welcome"), False, False)
    assert views.open_link(course, "web-khan-calculus") == ""  # online-only: nothing to open
    assert views.open_link(course, "no-such-id") == ""
    if not (paths.ROOT / "library/python-docs/python-3.12-tutorial.pdf").exists():
        pytest.skip("library/ is git-ignored: the page link needs the local PDF")
    assert "lumen:open?id=python-tutorial-312&page=13" in html and "open p. 13" in html


def test_week_and_home_pages_show_bars(course):
    assert "class='bar'" in views.week_page(course, course.weeks[0], set())
    stats = {"minutes_today": 5, "minutes_week": 75, "minutes_total": 600, "streak": 1, "cards_due": 0, "pace": "On pace.",
             "actual_week": 1, "expected_week": 1, "start": "2026-09-19", "total_weeks": 13, "days_per_week": 6}
    home = views.welcome_page(course, set(), stats)
    assert "class='bar'" in home and "this week 1 h 15 min" in home and "in total 10 h 00 min" in home


def test_week_page_shows_time_spent_per_lesson(course, tmp_path):
    from lumen.db import Database
    db = Database(tmp_path / "t.db")
    first = course.weeks[0].lessons[0]
    db.mark_started(first.id)
    db.add_study_time("2026-12-19", 90 * 60, first.id)
    seconds = db.seconds_by_lesson()
    assert seconds == {first.id: 5400}
    html = views.week_page(course, course.weeks[0], set(), seconds=seconds)
    assert "1 h 30 min" in html
    assert html.count("class='spent'") == 1, "a lesson with no time shows nothing"
    css = (views.paths.ASSETS / 'lumen.css').read_text(encoding='utf-8')
    assert '.spent {' in css, 'plain muted text, not the boxed .meta style'
    db.close()


def test_links_encode_plus_and_ampersand():
    assert views._q("a+b&c d") == "a%2Bb%26c%20d"


ALL_LESSONS = [(cid, c, l) for cid in list_curricula() for c in [load_course(paths.content_dir(cid))] for l in c.lessons]


@pytest.mark.parametrize("cid,course,lesson", ALL_LESSONS, ids=[f"{cid}:{l.id}" for cid, _, l in ALL_LESSONS])
def test_every_lesson_page_renders(cid, course, lesson):
    assert all(isinstance(o, str) for o in lesson.objectives), lesson.objectives
    views.lesson_page(course, lesson, completed=False, verified=False)
