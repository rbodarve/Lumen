from lumen import paths
from lumen.content import list_curricula
from lumen.db import Database
from lumen.study import progress_line


def test_every_curriculum_loads_without_problems(courses):
    assert paths.DEFAULT_CURRICULUM in courses
    for cid, course in courses.items():
        assert course.name and course.name != cid
        assert course.problems == []


def test_legacy_data_moves_into_default_curriculum_once(tmp_path, capsys):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "lumen.db").write_text("old progress")
    (tmp_path / "data" / "search.db").write_text("old index")
    paths.move_legacy_data(tmp_path)
    new = tmp_path / "data" / paths.DEFAULT_CURRICULUM
    assert (new / "lumen.db").read_text() == "old progress" and (new / "search.db").read_text() == "old index"
    assert not (tmp_path / "data" / "lumen.db").exists()
    # a second old copy never overwrites the moved one; it stays and is reported
    (tmp_path / "data" / "lumen.db").write_text("stray copy")
    paths.move_legacy_data(tmp_path)
    assert (new / "lumen.db").read_text() == "old progress"
    assert (tmp_path / "data" / "lumen.db").exists() and "was not moved" in capsys.readouterr().err


def test_last_completed():
    db = Database(":memory:")
    assert db.last_completed() is None
    db.set_completed("w01-01")
    assert db.last_completed()["lesson_id"] == "w01-01"


def test_picker_tile_opens_its_curriculum(app):
    from lumen.ui.picker import CurriculumPicker
    chosen = []
    picker = CurriculumPicker(chosen.append)
    assert picker.tiles.count() == len(list_curricula())
    picker.tiles.itemAt(0).widget().click()
    assert chosen == [list_curricula()[0]]
    picker.close()


def test_switch_curriculum_menu_calls_back(make_win):
    from qt_helpers import switch
    calls = []
    switch(make_win(on_switch=lambda: calls.append(1)))
    assert calls == [1]


def test_progress_line():
    assert progress_line(0, 0, None, None) == "0% finished · not started"
    assert progress_line(73, 0, None, "2026-12-01") == "0% finished · last studied 2026-12-01"
    assert progress_line(4, 1, "Backpropagation", "2026-12-02") == "25% finished · last done: Backpropagation (2026-12-02)"
    assert progress_line(200, 199, None, None).startswith("99%")


def test_closing_a_window_stops_its_timers(win):
    win._note_timer.start()
    win.close()
    assert not win._note_timer.isActive() and not win.timer.isActive()


def test_cached_course_notices_a_renamed_file(tmp_path, courses):
    """A rename keeps the file count, newest time and total size, but it still changes the course."""
    import shutil

    from lumen.content import load_course_cached
    src = next(iter(courses.values())).content_dir
    for name in ("curriculum.yaml", "resources.yaml"):
        shutil.copy(src / name, tmp_path / name)
    shutil.copytree(src / "week-01", tmp_path / "week-01")
    quiz = next((tmp_path / "week-01").glob("*.quiz.yaml"))
    wrong = quiz.rename(quiz.with_name(quiz.name.replace(".quiz.", ".quizz.")))
    before = load_course_cached(tmp_path)
    assert load_course_cached(tmp_path) is before  # nothing changed: reused
    wrong.rename(quiz)
    after = load_course_cached(tmp_path)
    assert sum(len(l.questions) for l in after.lessons) > sum(len(l.questions) for l in before.lessons)


def test_lesson_heading_matches_its_title(courses):
    """The course map, search and tooltips show the title; a page heading that differs looks like a different lesson."""
    import re
    bad = [(cid, l.id, m.group(1)) for cid, c in courses.items() for l in c.lessons
           if (m := re.search(r"^# (.+)$", l.body, re.M)) and m.group(1).strip() != l.title]
    assert not bad, bad


def test_local_file_paths_stay_short(courses):
    """Windows paths stop working at 260 characters; 180 leaves room for a project folder up to ~75 characters."""
    long = [(cid, rid, len(r["local_file"])) for cid, c in courses.items() for rid, r in c.resources.items()
            if len(r.get("local_file") or "") > 180]
    assert not long, long
