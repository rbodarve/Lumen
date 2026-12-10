from lumen import paths
from lumen.content import list_curricula, load_course
from lumen.db import Database
from lumen.study import progress_line


def test_every_curriculum_loads_without_problems():
    ids = list_curricula()
    assert paths.DEFAULT_CURRICULUM in ids
    for cid in ids:
        course = load_course(paths.content_dir(cid))
        assert course.name and course.name != cid
        assert course.problems == []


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


def test_switch_curriculum_menu_calls_back(app, tmp_path):
    from lumen.search import SearchIndex
    from lumen.ui.main_window import MainWindow
    calls = []
    db, si = Database(tmp_path / "t.db"), SearchIndex(tmp_path / "s.db")
    w = MainWindow(load_course(), db, si, on_switch=lambda: calls.append(1))
    menu = w.menuBar().actions()[0].menu()
    next(a for a in menu.actions() if a.text().startswith("Switch curriculum")).trigger()
    assert calls == [1]
    w.close()
    db.close()
    si.close()


def test_progress_line():
    assert progress_line(0, 0, None, None) == "0% finished · not started"
    assert progress_line(73, 0, None, "2026-12-01") == "0% finished · last studied 2026-12-01"
    assert progress_line(4, 1, "Backpropagation", "2026-12-02") == "25% finished · last done: Backpropagation (2026-12-02)"
    assert progress_line(200, 199, None, None).startswith("99%")


def test_closing_a_window_stops_its_timers(win):
    win._note_timer.start()
    win.close()
    assert not win._note_timer.isActive() and not win.timer.isActive()
