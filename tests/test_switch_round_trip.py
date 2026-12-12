"""The real run() start-up: picker -> AI/ML -> Switch -> picker -> DLAI -> Switch -> picker -> AI/ML."""
import sqlite3

import shiboken6
from PySide6.QtCore import QEvent, QTimer
from PySide6.QtWidgets import QApplication

from lumen import paths
from lumen.content import list_curricula
from lumen.ui import main_window as mw
from lumen.ui.picker import CurriculumPicker


def visible(cls):
    return [w for w in QApplication.topLevelWidgets() if isinstance(w, cls) and w.isVisible()]


def closed(conn_owner):
    try:
        conn_owner.conn.execute("SELECT 1")
        return False
    except sqlite3.ProgrammingError:
        return True


def switch(win):
    menu = win.menuBar().actions()[0].menu()
    next(a for a in menu.actions() if a.text().startswith("Switch curriculum")).trigger()


def test_switch_curriculum_round_trip(app, tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "data_dir", lambda cid: tmp_path / cid)  # never touch the real progress
    monkeypatch.setattr(paths, "move_legacy_data", lambda: None)
    monkeypatch.setattr(mw, "QApplication", lambda argv: app)  # run() reuses the test session's application
    seen, errors, old = [], [], {}

    def s1():
        p = visible(CurriculumPicker)
        seen.append(("start: one picker, one tile per curriculum, no window",
                     len(p) == 1 and p[0].tiles.count() == len(list_curricula()) and not visible(mw.MainWindow)))
        p[0].tiles.itemAt(0).widget().click()

    def s2():
        w = visible(mw.MainWindow)
        seen.append(("tile 1 opens AI/ML", len(w) == 1 and w[0].course.name == "AI/ML Engineering"
                     and not visible(CurriculumPicker)))
        old.update(win=w[0], db=w[0].db, search=w[0].search)
        switch(w[0])

    def s3():
        p = visible(CurriculumPicker)
        seen.append(("switch: picker back, window and databases closed",
                     len(p) == 1 and not visible(mw.MainWindow) and closed(old["db"]) and closed(old["search"])))
        p[0].tiles.itemAt(1).widget().click()

    def s4():
        QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)  # run the queued deleteLater now
        w = visible(mw.MainWindow)
        seen.append(("old window deleted", not shiboken6.isValid(old["win"])))
        seen.append(("tile 2 opens DeepLearning.AI", len(w) == 1 and w[0].course.name == "DeepLearning.AI"))
        switch(w[0])

    def s5():
        visible(CurriculumPicker)[0].tiles.itemAt(0).widget().click()

    def s6():
        w = visible(mw.MainWindow)
        seen.append(("back in AI/ML with a working database",
                     len(w) == 1 and w[0].course.name == "AI/ML Engineering" and not closed(w[0].db)))
        w[0].close()
        w[0].db.close()
        w[0].search.close()
        app.quit()

    def guarded(fn):
        def call():
            try:
                fn()
            except Exception as e:  # a failing step must not hang the event loop
                errors.append(f"{fn.__name__}: {e!r}")
                app.quit()
        return call

    for i, fn in enumerate((s1, s2, s3, s4, s5, s6), 1):
        QTimer.singleShot(1000 * i, guarded(fn))
    QTimer.singleShot(30_000, app.quit)  # safety net
    assert mw.run([]) == 0
    assert not errors, errors
    assert [name for name, ok in seen if not ok] == []
    assert len(seen) == 6
