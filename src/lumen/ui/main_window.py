"""Main window: course map (left) + page view (right)."""
from __future__ import annotations

import argparse
import sys

from PySide6.QtCore import QTimer, QUrl, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (QApplication, QInputDialog, QLabel, QMainWindow, QMessageBox, QSplitter, QToolBar,
                               QTreeWidget, QTreeWidgetItem)

from lumen import __version__, paths, views
from lumen.content import Course, load_course
from lumen.db import Database
from lumen.offline import BlockRemote, LocalPage

ROLE_KIND, ROLE_ID = Qt.ItemDataRole.UserRole, Qt.ItemDataRole.UserRole + 1


class MainWindow(QMainWindow):
    def __init__(self, course: Course, db: Database):
        super().__init__()
        self.course, self.db = course, db
        self.current_lesson: str | None = None
        self.setWindowTitle(f"Lumen {__version__}")
        self.resize(1280, 820)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumWidth(300)
        self.tree.itemSelectionChanged.connect(self._on_select)

        profile = QWebEngineProfile.defaultProfile()
        self._blocker = BlockRemote()  # keep a reference: Qt doesn't own it
        profile.setUrlRequestInterceptor(self._blocker)
        self.view = QWebEngineView()
        self.view.setPage(LocalPage(profile, self.view))

        split = QSplitter()
        split.addWidget(self.tree)
        split.addWidget(self.view)
        split.setStretchFactor(1, 1)
        split.setSizes([330, 950])
        self.setCentralWidget(split)

        bar = QToolBar("Lesson")
        bar.setMovable(False)
        self.addToolBar(bar)
        self.act_complete = QAction("Mark complete", self, checkable=True, shortcut=QKeySequence("Ctrl+D"))
        self.act_complete.toggled.connect(self._toggle_complete)
        self.act_verified = QAction("Verified ✓", self, checkable=True)
        self.act_verified.setToolTip("Tick once you've checked this lesson against its sources")
        self.act_verified.toggled.connect(self._toggle_verified)
        self.act_report = QAction("Report a problem…", self)
        self.act_report.triggered.connect(self._report)
        for a in (self.act_complete, self.act_verified, self.act_report):
            bar.addAction(a)
        self.status = QLabel()
        self.statusBar().addPermanentWidget(self.status)

        self._build_tree()
        self._set_lesson_actions(None)
        self._show_html(views.welcome_page(course, db.completed_ids()))

    # ---------- tree ----------
    def _build_tree(self) -> None:
        self.tree.clear()
        done = self.db.completed_ids()
        for w in self.course.weeks:
            n_done = sum(1 for l in w.lessons if l.id in done)
            label = f"Week {w.number}: {w.title}" + (f"   ({n_done}/{len(w.lessons)})" if w.lessons else "")
            wi = QTreeWidgetItem([label])
            wi.setData(0, ROLE_KIND, "week")
            wi.setData(0, ROLE_ID, w.number)
            for l in w.lessons:
                li = QTreeWidgetItem([("✓ " if l.id in done else "    ") + l.title])
                li.setData(0, ROLE_KIND, "lesson")
                li.setData(0, ROLE_ID, l.id)
                wi.addChild(li)
            self.tree.addTopLevelItem(wi)
        total = len(self.course.lessons)
        self.status.setText(f"{len(done & {l.id for l in self.course.lessons})} of {total} lessons completed")

    def _on_select(self) -> None:
        items = self.tree.selectedItems()
        if not items:
            return
        kind, ident = items[0].data(0, ROLE_KIND), items[0].data(0, ROLE_ID)
        if kind == "lesson":
            self.open_lesson(ident)
        elif kind == "week":
            week = next(w for w in self.course.weeks if w.number == ident)
            self._set_lesson_actions(None)
            self._show_html(views.week_page(self.course, week, self.db.completed_ids()))

    # ---------- lessons ----------
    def open_lesson(self, lesson_id: str) -> None:
        lesson = self.course.lesson(lesson_id)
        if not lesson:
            return
        self.db.mark_started(lesson_id)
        self._set_lesson_actions(lesson_id)
        self._show_html(views.lesson_page(self.course, lesson, lesson_id in self.db.completed_ids(),
                                          lesson_id in self.db.verified_ids()))

    def _set_lesson_actions(self, lesson_id: str | None) -> None:
        self.current_lesson = lesson_id
        for a in (self.act_complete, self.act_verified, self.act_report):
            a.setEnabled(lesson_id is not None)
        for a, ids in ((self.act_complete, self.db.completed_ids()), (self.act_verified, self.db.verified_ids())):
            a.blockSignals(True)
            a.setChecked(lesson_id in ids if lesson_id else False)
            a.blockSignals(False)

    def _toggle_complete(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.set_completed(self.current_lesson, checked)
            self._refresh()

    def _toggle_verified(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.set_verified(self.current_lesson, checked)
            self._refresh()

    def _report(self) -> None:
        if not self.current_lesson:
            return
        text, ok = QInputDialog.getMultiLineText(self, "Report a problem", "What looks wrong or confusing?")
        if ok and text.strip():
            self.db.add_error_report(self.current_lesson, text)
            QMessageBox.information(self, "Saved", "Thanks. It'll be reviewed in the next content session.")

    def _refresh(self) -> None:
        lesson = self.current_lesson
        self._build_tree()
        if lesson:
            self._select_lesson(lesson)

    def _select_lesson(self, lesson_id: str) -> None:
        for i in range(self.tree.topLevelItemCount()):
            wi = self.tree.topLevelItem(i)
            for j in range(wi.childCount()):
                if wi.child(j).data(0, ROLE_ID) == lesson_id:
                    wi.setExpanded(True)
                    self.tree.setCurrentItem(wi.child(j))
                    return

    def _show_html(self, html: str) -> None:
        # base URL = assets folder, so katex/ and lumen.css resolve locally
        self.view.setHtml(html, QUrl.fromLocalFile(str(paths.ASSETS) + "/"))


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lumen")
    parser.add_argument("--open", help="lesson id to open at start")
    parser.add_argument("--screenshot", help="save a PNG of the window after loading, then quit (for testing)")
    parser.add_argument("--scroll", type=int, default=0, help="with --screenshot: scroll the page down this many pixels first")
    args, qt_args = parser.parse_known_args(argv if argv is not None else sys.argv[1:])
    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("Lumen")
    course = load_course()
    db = Database(paths.DB_PATH)
    win = MainWindow(course, db)
    win.show()
    if args.open:
        win._select_lesson(args.open)
    if args.screenshot:
        def snap():
            win.grab().save(args.screenshot)
            app.quit()
        if args.scroll:
            QTimer.singleShot(4000, lambda: win.view.page().runJavaScript(f"window.scrollTo(0, {args.scroll})"))
        QTimer.singleShot(5500, snap)
    code = app.exec()
    db.close()
    return code
