"""Main window: course map (left) + page / quiz / flashcards (right) + notes panel."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from typing import Callable
from urllib.parse import parse_qs

from PySide6.QtCore import QThreadPool, QTimer, QUrl, Qt, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWidgets import (QApplication, QDockWidget, QHeaderView, QInputDialog, QLabel, QLineEdit, QMainWindow,
                               QMessageBox, QPlainTextEdit, QProgressBar, QSplitter, QStackedWidget, QToolBar, QTreeWidget,
                               QTreeWidgetItem)

from lumen import __version__, backup, checker, emblem, library, paths, settings, themes, views
from lumen.content import Course, load_course, load_course_cached
from lumen.db import Database
from lumen.search import SearchIndex
from lumen.study import actual_week, expected_week, pace_message, streak, weak_lessons, week_quiz
from lumen.ui.cards_widget import CardsWidget
from lumen.ui.common import show_html, web_view
from lumen.ui.pace_dialog import PaceDialog, pace_settings
from lumen.ui.picker import CurriculumPicker
from lumen.ui.quiz_widget import QuizWidget

ROLE_KIND, ROLE_ID = Qt.ItemDataRole.UserRole, Qt.ItemDataRole.UserRole + 1


def _shorten_label(text: str, limit: int) -> str:
    """Shorten a long tree label to a word boundary with an ellipsis, rather than letting Qt cut it
    mid-word wherever the column's pixel width happens to run out (the full title is still the tooltip)."""
    if len(text) <= limit:
        return text
    cut = text.rfind(" ", 0, limit)
    return (text[:cut] if cut > 0 else text[:limit]).rstrip(",") + "…"


def _lesson_label(lesson, done: set) -> str:
    return _shorten_label(("✓ " if lesson.id in done else "    ") + lesson.title, 40)


def _week_tooltip(week, n_done: int) -> str:
    title = f"Week {week.number}: {week.title}"
    return title + (f" ({n_done} of {len(week.lessons)} lessons done)" if week.lessons else "")


def open_folder(folder) -> None:
    """Show a folder in the system file manager (Windows Explorer)."""
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
TICK_SECONDS = 60  # study time is counted in 1-minute steps while the window is active


class MainWindow(QMainWindow):
    checks_done = Signal(str, str, dict)  # lesson id, exercise id, run: sent from the worker thread, handled on the GUI thread

    def __init__(self, course: Course, db: Database, search: SearchIndex, on_switch: Callable[[], None] | None = None):
        super().__init__()
        self.course, self.db, self.search = course, db, search
        self._checking = False  # one check run at a time
        self._closed = False  # a run that ends after the window closed is dropped (its database may be closed)
        self._lesson_shown: str | None = None
        self.checks_done.connect(self._on_checks_done)
        self.current_lesson: str | None = None
        self.current_week: int | None = None
        self.setWindowTitle(f"Lumen {__version__} · {course.name}")
        if course.content_dir:
            self.setWindowIcon(QIcon(emblem.pixmap(course.content_dir, emblem.badge(course.name, course.badge), 256)))
        self.resize(1320, 840)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumWidth(340)
        self.tree.setColumnCount(2)  # title | progress bar (weeks only)
        head = self.tree.header()
        head.setStretchLastSection(False)
        head.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        head.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        head.resizeSection(1, 46)  # just enough for "N/M"; the rest goes to the title column
        self.tree.itemSelectionChanged.connect(self._on_select)

        self.view = web_view()
        s = self.view.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)    # built-in PDF viewer
        s.setAttribute(QWebEngineSettings.WebAttribute.PdfViewerEnabled, True)
        self.view.page().internalLink.connect(self._on_link)
        self._scroll_to: str | None = None  # element id to scroll to after the next page load (keeps your place)
        self.view.loadFinished.connect(self._after_load)
        self.quiz = QuizWidget(db, course)
        self.quiz.view.page().internalLink.connect(self._on_link)  # "See: <source>" links in quiz explanations
        self.quiz.finished.connect(self._back_to_page)
        self.cards = CardsWidget(db)
        self.cards.finished.connect(self._back_to_page)
        self.cards.reviewed.connect(self._update_card_count)
        self.stack = QStackedWidget()
        for w in (self.view, self.quiz, self.cards):
            self.stack.addWidget(w)

        split = QSplitter()
        split.addWidget(self.tree)
        split.addWidget(self.stack)
        split.setStretchFactor(1, 1)
        split.setSizes([420, 900])
        self.setCentralWidget(split)

        # notes panel (one note per lesson, saved automatically)
        self.notes = QPlainTextEdit()
        self.notes.textChanged.connect(lambda: self._note_timer.start())
        self._note_timer = QTimer(self, singleShot=True, interval=800, timeout=self._save_note)
        self.notes_dock = QDockWidget("Notes", self)
        self.notes_dock.setWidget(self.notes)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.notes_dock)
        self.notes_dock.hide()

        bar = QToolBar("Study")
        bar.setMovable(False)
        self.addToolBar(bar)
        self.act_home = QAction("Home", self, triggered=self.show_home)
        self.act_library = QAction("Library", self, triggered=self.show_library)
        self.act_complete = QAction("Mark complete", self, checkable=True, shortcut=QKeySequence("Ctrl+D"))
        self.act_complete.triggered.connect(self._toggle_complete)
        self.act_verified = QAction("Verify against sources", self, checkable=True)
        self.act_verified.setToolTip("Tick once you've checked this lesson against its sources")
        self.act_verified.triggered.connect(self._toggle_verified)
        self.act_bookmark = QAction("☆ Bookmark", self, checkable=True, shortcut=QKeySequence("Ctrl+B"))
        self.act_bookmark.triggered.connect(self._toggle_bookmark)
        # `triggered` fires only for the user; the label follows every state change, including setChecked() in code
        for act, (off, on) in ((self.act_complete, ("Mark complete", "✓ Completed")),
                               (self.act_verified, ("Verify against sources", "✓ Verified")),
                               (self.act_bookmark, ("☆ Bookmark", "★ Bookmarked"))):
            act.toggled.connect(lambda checked, a=act, off=off, on=on: a.setText(on if checked else off))
        self.act_notes = self.notes_dock.toggleViewAction()
        self.act_notes.setText("Notes")
        self.act_notes.setShortcut(QKeySequence("Ctrl+Shift+N"))  # Ctrl+N means "New" in most apps
        self.act_report = QAction("Report a problem…", self, triggered=self._report)
        self.act_quiz = QAction("Take quiz", self, triggered=self._start_quiz, shortcut=QKeySequence("Ctrl+T"))  # Ctrl+Q means "Quit" in most apps
        self.act_cards = QAction("Review cards", self, triggered=self._start_cards, shortcut=QKeySequence("Ctrl+R"))
        for a in (self.act_home, self.act_library, None, self.act_complete, self.act_verified, self.act_bookmark,
                  self.act_notes, self.act_report, None, self.act_quiz, self.act_cards, None):
            bar.addSeparator() if a is None else bar.addAction(a)
        self.search_box = QLineEdit(placeholderText="Search lessons, notes, library…  (Ctrl+F)")
        self.search_box.setMaximumWidth(340)
        self.search_box.returnPressed.connect(lambda: self.run_search(self.search_box.text()))
        bar.addWidget(self.search_box)
        self.addAction(QAction(self, shortcut=QKeySequence("Ctrl+F"), triggered=lambda: self.search_box.setFocus()))

        menu = self.menuBar().addMenu("Study")
        menu.addAction(QAction("Set pace…", self, triggered=self._set_pace))
        menu.addAction(QAction("Problem reports", self, triggered=self.show_reports))
        menu.addSeparator()
        menu.addAction(QAction("Back up my data", self, triggered=self._backup))
        menu.addAction(QAction("Rebuild search index", self, triggered=lambda: self._ensure_source_index(force=True)))
        if on_switch:
            menu.addSeparator()
            menu.addAction(QAction("Switch curriculum…", self, triggered=lambda: self._leave_quiz_ok() and on_switch()))
        self.status = QLabel()
        self.statusBar().addPermanentWidget(self.status)

        self._activate_cards()
        self._build_tree()
        self._set_context(None, None)
        self.show_home()

        self.timer = QTimer(self, interval=TICK_SECONDS * 1000, timeout=self._tick)
        self.timer.start()

    # ---------- pages ----------
    def _leave_quiz_ok(self) -> bool:
        """Ask before leaving a quiz that has answers. Yes ends the quiz (its answers are already saved)."""
        if self.stack.currentWidget() is not self.quiz or not self.quiz.in_progress():
            return True
        if QMessageBox.question(self, "Leave the quiz?", "Your answers so far are saved, but this quiz ends "
                                "and you won't see its score.") != QMessageBox.StandardButton.Yes:
            return False
        self.quiz.done = True
        return True

    def _page(self, html: str) -> None:
        self.stack.setCurrentWidget(self.view)
        show_html(self.view, html)
        self._home_shown = False  # show_home sets it back after its own _page call
        self._lesson_shown: str | None = None  # open_lesson sets it after its own _page call

    def _exercise_keys(self) -> set[str]:
        """Keys of the exercises in the current content (stored rows may name removed ones)."""
        return {views.exercise_key(l, x) for l in self.course.lessons for x in l.exercises}

    def stats(self) -> dict:
        today = date.today()
        course_weeks = len(self.course.weeks)
        start, total_weeks, per_week = pace_settings(self.db, course_weeks)
        done = self.db.completed_ids()
        exp = expected_week(start, today, per_week, total_weeks, course_weeks)
        act = actual_week([[l.id for l in w.lessons] for w in self.course.weeks], done)
        days_per_course_week = per_week * total_weeks / course_weeks if course_weeks else per_week
        days = {date.fromisoformat(d) for d in self.db.study_days()}
        monday = today - timedelta(days=today.weekday())
        ex_keys = self._exercise_keys()
        ex_status = {k: s for k, s in self.db.exercise_statuses().items() if k in ex_keys}
        return {"expected_week": exp, "actual_week": act, "pace": pace_message(exp, act, days_per_course_week),
                "streak": streak(days, today), "minutes_today": self.db.seconds_on(today.isoformat()) // 60,
                "minutes_week": self.db.seconds_since(monday.isoformat()) // 60, "minutes_total": self.db.total_seconds() // 60,
                "exercises_total": len(ex_keys), "exercises_attempted": len(ex_status),
                "exercises_needed": sum(1 for s in ex_status.values() if s == "needed_solution"),
                "cards_due": len(self._due_cards()), "start": start.isoformat(),
                "total_weeks": total_weeks, "days_per_week": per_week, "open_reports": len(self.db.open_error_reports())}

    def _leave_lesson_ok(self) -> bool:
        """Before a page that isn't a lesson: confirm leaving a quiz, then clear the lesson context."""
        if not self._leave_quiz_ok():
            return False
        self.tree.clearSelection()
        self._set_context(None, None)
        return True

    def show_home(self) -> None:
        if not self._leave_lesson_ok():
            return
        known = {(q.lesson_id, q.id) for l in self.course.lessons for q in l.questions}
        weak = weak_lessons(self.db.quiz_accuracy_by_lesson(known), self.db.card_lapses_by_lesson(),
                            self.db.exercise_stats_by_lesson(self._exercise_keys()))
        n_wrong = sum(1 for k in self.db.wrong_questions() if k in known)
        extra = views.weak_topics_html(self.course, weak, n_wrong) + views.bookmarks_html(self.course, self.db.bookmarked_ids())
        self._page(views.welcome_page(self.course, self.db.completed_ids(), self.stats(), extra))
        self._home_shown = True

    def show_library(self) -> None:
        if self._leave_lesson_ok():
            self._page(views.library_page(self.course))

    def show_reports(self) -> None:
        if self._leave_lesson_ok():
            self._page(views.reports_page(self.course, self.db.open_error_reports()))

    # ---------- internal links (lumen:...) ----------
    def _on_link(self, url: QUrl) -> None:
        if not self._leave_quiz_ok():  # e.g. a "See: <source>" link in a quiz explanation
            return
        action, q = url.path(), {k: v[0] for k, v in parse_qs(url.query()).items()}
        rid = q.get("id", "")
        if action == "resource":
            self._page(views.resource_page(self.course, rid))
        elif action == "open":
            p = library.local_path(self.course.resources.get(rid, {}))
            if p:
                self._open_path(p, rid, page=q.get("page"))
        elif action == "file":
            p = paths.ROOT / q.get("path", "")
            if p.is_file() and library.inside_root(p):
                self._open_path(p, rid)
        elif action == "transcript":
            files = library.transcript_files(self.course.resources.get(rid, {}))
            n = q.get("n", "0")
            if n.isdigit() and int(n) < len(files):  # a hand-made link may carry a non-number
                self._page(views.transcript_page(self.course, rid, files[int(n)]))
        elif action == "lesson":
            self._select_lesson(rid)
        elif action == "resolve" and rid.isdigit():
            self.db.resolve_error_report(int(rid))
            self.show_reports()
        elif action == "reports":
            self.show_reports()
        elif action == "practice":
            self._start_practice()
        elif action in ("exercise", "exfile", "excheck", "exfolder"):
            self._exercise_action(action, q.get("lesson", ""), rid, q.get("status"))

    # ---------- exercises ----------
    def _find_exercise(self, lesson_id: str, ex_id: str):
        lesson = self.course.lesson(lesson_id)
        ex = next((x for x in lesson.exercises if x.id == ex_id), None) if lesson else None
        return lesson, ex

    def _exercise_action(self, action: str, lesson_id: str, ex_id: str, status: str | None) -> None:
        lesson, ex = self._find_exercise(lesson_id, ex_id)
        if not ex:
            return
        key = views.exercise_key(lesson, ex)
        path = checker.work_file(lesson.id, lesson.week, ex.id)
        if action == "exercise":
            if status not in ("done", "needed_solution", "clear"):
                return  # ignore malformed links instead of hitting the database constraint
            self.db.set_exercise_status(key, lesson.id, None if status == "clear" else status)
        elif action == "exfile":
            checker.ensure_file(path, ex.starter, ex.title)
        elif action == "exfolder":
            path.parent.mkdir(parents=True, exist_ok=True)
            open_folder(path.parent)
            return
        elif action == "excheck":
            if self._checking:
                self.statusBar().showMessage("Checks are already running…", 3000)
                return
            self._checking = True
            self.statusBar().showMessage(f"Running the checks for “{ex.title}”…")
            checks, timeout = ex.checks, settings.load()["exercise_timeout"]
            # the subprocess runs in a pool thread, so the window stays responsive for up to the time limit
            def work() -> None:
                try:
                    run = checker.run_checks(path, checks, timeout)
                except Exception as e:  # always answer, or the window would wait forever
                    run = {"passed": 0, "total": len(checks), "results": [], "output": "", "error": f"The checker failed: {e}"}
                try:
                    self.checks_done.emit(lesson.id, ex.id, run)
                except RuntimeError:  # the window was closed and deleted meanwhile
                    pass

            QThreadPool.globalInstance().start(work)
            return
        self._scroll_to = f"ex-{ex.id}"
        self.open_lesson(lesson.id)

    def _on_checks_done(self, lesson_id: str, ex_id: str, run: dict) -> None:
        self._checking = False
        if self._closed:
            return
        lesson, ex = self._find_exercise(lesson_id, ex_id)
        if not ex:
            return
        result = run["error"] or f"{run['passed']}/{run['total']} passed"
        self.statusBar().showMessage(f"Checks for “{ex.title}”: {result}", 8000)
        key = views.exercise_key(lesson, ex)
        self.db.record_run(key, lesson.id, run["passed"], run["total"], json.dumps(run))
        if checker.all_passed(run) and self.db.exercise_statuses().get(key) != "needed_solution":  # passing after the solution is still "needed"
            self.db.set_exercise_status(key, lesson.id, "done")
        if self._lesson_shown == lesson.id and self.stack.currentWidget() is self.view:  # still on that lesson: show the result
            self._scroll_to = f"ex-{ex.id}"
            self.open_lesson(lesson.id)

    def _ex_state(self, lesson) -> dict:
        runs = {k: json.loads(r["details"]) for k, r in self.db.latest_runs().items() if k.startswith(lesson.id + ":")}
        files = {}
        for x in lesson.exercises:
            p = checker.work_file(lesson.id, lesson.week, x.id)
            files[views.exercise_key(lesson, x)] = str(p) if p.exists() else ""
        return {"statuses": self.db.exercise_statuses(), "runs": runs, "files": files}

    def _after_load(self, ok: bool) -> None:
        if ok and self._scroll_to:
            self.view.page().runJavaScript(f"var el=document.getElementById({json.dumps(self._scroll_to)});"
                                           "if(el) el.scrollIntoView({block:'start'});")
        self._scroll_to = None

    def _start_practice(self) -> None:
        """A quiz made of every question whose latest answer was wrong."""
        by_key = {(q.lesson_id, q.id): q for l in self.course.lessons for q in l.questions}
        qs = [by_key[k] for k in self.db.wrong_questions() if k in by_key]
        if qs:
            self.quiz.start(qs, "Practise my mistakes")
            self.stack.setCurrentWidget(self.quiz)

    def _open_path(self, p, rid: str, page: str | None = None) -> None:
        kind = library.open_kind(p)
        title = self.course.resources.get(rid, {}).get("title", p.name)
        if kind == "pdf":
            self.stack.setCurrentWidget(self.view)
            url = QUrl.fromLocalFile(str(p))
            if page and page.isdigit():
                url.setFragment(f"page={page}")  # the built-in PDF viewer jumps to this page
            self.view.setUrl(url)
        elif kind == "html":
            target = p / "index.html" if p.is_dir() else p
            self.stack.setCurrentWidget(self.view)
            self.view.setUrl(QUrl.fromLocalFile(str(target)))
        elif kind == "folder":
            self._page(views.folder_page(title, p, rid))
        else:
            self._page(views.text_file_page(p, kind))

    # ---------- search ----------
    def _ensure_source_index(self, force: bool = False) -> None:
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        self.statusBar().showMessage("Building the library search index (first time takes a little while)…")
        QApplication.processEvents()
        try:
            if force:
                self.search.index_course(self.course, force=True)
            n = self.search.index_sources(self.course, force=force)
        finally:
            QApplication.restoreOverrideCursor()
        self.statusBar().showMessage(f"Search index updated ({n} passages)." if n else "Search index is up to date.", 5000)

    def run_search(self, text: str) -> None:
        text = text.strip()
        if not text:
            self.statusBar().showMessage("Type a word to search for.", 5000)
            return
        if not self._leave_lesson_ok():
            return
        self._ensure_source_index()
        words = re.findall(r"\w+", text)
        self._page(views.search_page(self.course, text, self.search.search(text), self.db.search_notes(words)))

    # ---------- tree ----------
    def _build_tree(self) -> None:
        self.tree.blockSignals(True)
        self.tree.clear()
        done = self.db.completed_ids()
        for w in self.course.weeks:
            n_done = sum(1 for l in w.lessons if l.id in done)
            wi = QTreeWidgetItem([_shorten_label(f"Week {w.number}: {w.title}", 46)])
            wi.setToolTip(0, _week_tooltip(w, n_done))
            wi.setData(0, ROLE_KIND, "week")
            wi.setData(0, ROLE_ID, w.number)
            for l in w.lessons:
                li = QTreeWidgetItem([_lesson_label(l, done)])
                li.setToolTip(0, l.title)
                li.setData(0, ROLE_KIND, "lesson")
                li.setData(0, ROLE_ID, l.id)
                wi.addChild(li)
            self.tree.addTopLevelItem(wi)
            if w.lessons:  # progress bar for the week
                bar = QProgressBar(maximum=len(w.lessons), value=n_done, textVisible=True)
                bar.setFormat("%v/%m")
                bar.setMaximumHeight(14)
                self.tree.setItemWidget(wi, 1, bar)
        self.tree.blockSignals(False)
        self._update_status(done)

    def _update_status(self, done: set) -> None:
        total = len(self.course.lessons)
        self.status.setText(f"{len(done & {l.id for l in self.course.lessons})} of {total} lessons completed")
        self._update_card_count()

    def _show_week(self, number: int) -> None:
        week = self.course.week(number)
        self._page(views.week_page(self.course, week, self.db.completed_ids(), self.db.exercise_statuses(),
                                   self.db.seconds_by_lesson()))

    def _on_select(self) -> None:
        items = self.tree.selectedItems()
        if not items:
            return
        if not self._leave_quiz_ok():  # stay in the quiz; put the selection back so the clicked row can be clicked again
            self.tree.blockSignals(True)
            self.tree.clearSelection()
            if self.current_lesson:
                self._select_lesson(self.current_lesson, reload=False)
            self.tree.blockSignals(False)
            return
        kind, ident = items[0].data(0, ROLE_KIND), items[0].data(0, ROLE_ID)
        if kind == "lesson":
            self.open_lesson(ident)
        elif kind == "week":
            self._set_context(None, ident)
            self._show_week(ident)

    # ---------- lessons ----------
    def open_lesson(self, lesson_id: str) -> None:
        lesson = self.course.lesson(lesson_id)
        if not lesson:
            return
        self.db.mark_started(lesson_id)
        self._set_context(lesson_id, lesson.week)
        self._page(views.lesson_page(self.course, lesson, lesson_id in self.db.completed_ids(),
                                     self._is_verified(lesson_id), self._ex_state(lesson)))
        self._lesson_shown = lesson_id

    def _is_verified(self, lesson_id: str) -> bool:
        """Verified in the lesson file, or ticked by the learner."""
        lesson = self.course.lesson(lesson_id)
        return bool(lesson and lesson.verified) or lesson_id in self.db.verified_ids()

    def _set_context(self, lesson_id: str | None, week: int | None) -> None:
        if self._note_timer.isActive():  # save pending edits for the previous lesson
            self._note_timer.stop()
            self._save_note()
        self.current_lesson, self.current_week = lesson_id, week
        for a in (self.act_complete, self.act_verified, self.act_report, self.act_bookmark):
            a.setEnabled(lesson_id is not None)
        lesson = self.course.lesson(lesson_id) if lesson_id else None
        if lesson and lesson.verified:
            self.act_verified.setEnabled(False)  # the lesson file says verified; a tick can't undo that
        # setChecked fires `toggled` (labels follow) but not `triggered`, so nothing is written to the database
        self.act_complete.setChecked(bool(lesson_id) and lesson_id in self.db.completed_ids())
        self.act_verified.setChecked(bool(lesson_id) and self._is_verified(lesson_id))
        self.act_bookmark.setChecked(bool(lesson_id) and lesson_id in self.db.bookmarked_ids())
        self.notes.blockSignals(True)
        self.notes.setPlainText(self.db.get_note(lesson_id) if lesson_id else "")
        self.notes.setReadOnly(lesson_id is None)
        self.notes.setPlaceholderText("Your notes for this lesson (saved automatically)." if lesson_id else "Open a lesson to take notes.")
        self.notes.blockSignals(False)
        self.act_quiz.setEnabled(bool(self._quiz_questions()))
        self.act_quiz.setText("Take week quiz" if lesson_id is None and week else "Take quiz")

    def _save_note(self) -> None:
        if self.current_lesson:
            self.db.set_note(self.current_lesson, self.notes.toPlainText())

    def _toggle_complete(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.set_completed(self.current_lesson, checked)
            self._activate_cards()
            self._refresh()

    def _toggle_verified(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.set_verified(self.current_lesson, checked)
            self._refresh()

    def _toggle_bookmark(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.toggle_bookmark(self.current_lesson)

    def _report(self) -> None:
        if not self.current_lesson:
            return
        text, ok = QInputDialog.getMultiLineText(self, "Report a problem", "What looks wrong or confusing?")
        if ok and text.strip():
            self.db.add_error_report(self.current_lesson, text)
            QMessageBox.information(self, "Saved", "Thanks. It'll be reviewed in the next content session.")

    def _refresh(self) -> None:
        """Update the course map and status after a change, without reloading the page (keeps your scroll position)."""
        lesson = self.current_lesson
        if lesson:
            self._update_tree_week(self.course.lesson(lesson).week)
            status = views.lesson_status(lesson in self.db.completed_ids(), self._is_verified(lesson))
            self.view.page().runJavaScript(f"var s=document.getElementById('lesson-status');"
                                           f"if(s) s.textContent={json.dumps(status)};")

    def _update_tree_week(self, number: int) -> None:
        """Re-label one week's lessons and its progress bar after a completion change (the rest of the tree stays)."""
        done = self.db.completed_ids()
        week = self.course.week(number)
        for i in range(self.tree.topLevelItemCount()):
            wi = self.tree.topLevelItem(i)
            if wi.data(0, ROLE_ID) != number:
                continue
            for j, l in enumerate(week.lessons):
                wi.child(j).setText(0, _lesson_label(l, done))
            n_done = sum(1 for l in week.lessons if l.id in done)
            wi.setToolTip(0, _week_tooltip(week, n_done))
            self.tree.itemWidget(wi, 1).setValue(n_done)
        self._update_status(done)

    def _select_lesson(self, lesson_id: str, reload: bool = True) -> None:
        for i in range(self.tree.topLevelItemCount()):
            wi = self.tree.topLevelItem(i)
            for j in range(wi.childCount()):
                if wi.child(j).data(0, ROLE_ID) == lesson_id:
                    wi.setExpanded(True)
                    if self.tree.currentItem() is wi.child(j) and wi.child(j).isSelected():  # else re-select: Home clears it
                        if reload:
                            self.open_lesson(lesson_id)
                    else:
                        self.tree.setCurrentItem(wi.child(j))
                    return

    def _back_to_page(self) -> None:
        if not self._leave_quiz_ok():  # the quiz's Back button
            return
        self.stack.setCurrentWidget(self.view)
        if self.current_lesson:
            self.open_lesson(self.current_lesson)
        elif self.current_week:  # e.g. after a week quiz: back to that week's page
            self._show_week(self.current_week)
        else:
            self.show_home()

    # ---------- quizzes ----------
    def _quiz_questions(self):
        if self.current_lesson:
            lesson = self.course.lesson(self.current_lesson)
            return lesson.questions if lesson else []
        if self.current_week:
            week = self.course.week(self.current_week)
            return week_quiz([q for l in week.lessons for q in l.questions])
        return []

    def _start_quiz(self) -> None:
        qs = self._quiz_questions()
        if not qs or not self._leave_quiz_ok():
            return
        title = self.course.lesson(self.current_lesson).title if self.current_lesson else f"Week {self.current_week} quiz"
        self.quiz.start(qs, title)
        self.stack.setCurrentWidget(self.quiz)

    # ---------- flashcards ----------
    def _activate_cards(self) -> None:
        """Cards of completed lessons join the review queue (due immediately)."""
        done = self.db.completed_ids()
        keys = {l.id: [c.key for c in l.cards] for l in self.course.lessons if l.id in done and l.cards}
        self.db.activate_cards(keys, date.today().isoformat())

    def _due_cards(self):
        """Due cards that still exist in the content (a card removed from a lesson file is skipped).
        Cards of a lesson that is no longer completed are hidden; their schedule stays saved for when it is."""
        done = self.db.completed_ids()
        by_key = {c.key: c for l in self.course.lessons if l.id in done for c in l.cards}
        return [by_key[r["card_id"]] for r in self.db.due_cards(date.today().isoformat()) if r["card_id"] in by_key]

    def _update_card_count(self) -> None:
        self.act_cards.setText(f"Review cards ({len(self._due_cards())})")

    def _start_cards(self) -> None:
        if not self._leave_quiz_ok():
            return
        self.cards.start(self._due_cards())
        self.stack.setCurrentWidget(self.cards)

    # ---------- pace, time, backup ----------
    def _set_pace(self) -> None:
        # refresh the home page's pace line; any other page (library, search, a lesson) stays where it is
        if PaceDialog(self.db, len(self.course.weeks), self).exec() and self._home_shown \
                and self.stack.currentWidget() is self.view:
            self.show_home()

    def _tick(self) -> None:
        if self.isActiveWindow() and not self.isMinimized():
            self.db.add_study_time(date.today().isoformat(), TICK_SECONDS, self.current_lesson)

    def _backup(self) -> None:
        """A personal copy on this disk (never uploaded): progress database, notes, problem reports, course content."""
        self._save_note()
        dest = paths.ROOT / "backups" / self.course.content_dir.name  # one folder per curriculum
        files = backup.make_backup(self.db, self.course, dest)
        QMessageBox.information(self, "Backed up", "Saved to " + str(dest) + ":\n" +
                                "\n".join(f"  {k}: {p.name}" for k, p in files.items()))

    def closeEvent(self, event) -> None:  # noqa: N802
        if not self._leave_quiz_ok():
            event.ignore()
            return
        self._closed = True  # nor may a check run that ends later
        self._note_timer.stop()  # no timer may write after a curriculum switch closes the databases
        self.timer.stop()
        self._save_note()
        super().closeEvent(event)


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lumen")
    parser.add_argument("--open", help="lesson id to open at start")
    parser.add_argument("--screenshot", help="save a PNG after loading, then quit (for testing). Shows the picker "
                        "unless --curriculum, --open, --action or --db opens a curriculum directly")
    parser.add_argument("--scroll", type=int, default=0, help="with --screenshot: scroll the page down this many pixels first")
    parser.add_argument("--db", help="use this database file instead of data/<curriculum>/lumen.db (for testing). "
                        "One file holds one curriculum, so --db opens it directly and turns off switching")
    parser.add_argument("--action", choices=["quiz", "cards", "week", "library", "search", "resource", "open", "link"],
                        help="with --screenshot: open this screen first")
    parser.add_argument("--arg", default="", help="argument for --action (search text or resource id)")
    parser.add_argument("--curriculum", help="open this curriculum (folder name under content/) without the picker; "
                        f"--open, --action, --db and --list-reports use {paths.DEFAULT_CURRICULUM} when it is left out")
    parser.add_argument("--list-reports", action="store_true",
                        help="print open problem reports as Markdown and exit (for content sessions; no window)")
    args, qt_args = parser.parse_known_args(argv if argv is not None else sys.argv[1:])
    paths.move_legacy_data()
    if args.list_reports:
        cid = args.curriculum or paths.DEFAULT_CURRICULUM
        db = Database(args.db or paths.db_path(cid))
        print(backup.reports_markdown(db, load_course(paths.content_dir(cid))))
        db.close()
        return 0
    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("Lumen")
    themes.apply_qt(app, settings.load()["theme"])
    pickers: list[CurriculumPicker] = []  # the picker on screen, if any (a fresh one each time, so progress is current)

    def open_curriculum(cid: str) -> MainWindow:
        course = load_course_cached(paths.content_dir(cid))
        search = SearchIndex(paths.data_dir(cid) / "search.db")  # creates data/<cid>/ on first use
        search.index_course(course)
        win = MainWindow(course, Database(args.db or paths.db_path(cid)), search,
                         on_switch=None if args.db else lambda: show_picker(win))
        win.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)  # a switch frees the old window and its web view
        win.show()
        if pickers:
            pickers.pop().close()
        return win

    def show_picker(win: MainWindow | None = None) -> None:
        pickers.append(CurriculumPicker(open_curriculum))
        pickers[-1].show()  # before closing the window, so the app never has zero windows and quits
        if win:
            win.close()
            win.db.close()
            win.search.close()

    if not (args.curriculum or args.open or args.action or args.db):
        show_picker()
        if args.screenshot:
            QTimer.singleShot(1500, lambda: (pickers[-1].grab().save(args.screenshot), app.quit()))  # no web view to wait for
        return app.exec()
    win = open_curriculum(args.curriculum or paths.DEFAULT_CURRICULUM)
    if args.open:
        win._select_lesson(args.open)
    if args.action == "quiz":
        win._start_quiz()
    elif args.action == "cards":
        win._start_cards()
    elif args.action == "week" and win.course.weeks:
        win.tree.setCurrentItem(win.tree.topLevelItem(0))
    elif args.action == "library":
        win.show_library()
    elif args.action == "search":
        win.search_box.setText(args.arg)
        win.run_search(args.arg)
    elif args.action in ("resource", "open"):
        win._on_link(QUrl(f"lumen:{args.action}?id={args.arg}"))
    elif args.action == "link":
        win._on_link(QUrl(args.arg))
    if args.screenshot:
        def snap():
            win.grab().save(args.screenshot)
            app.quit()

        done = []

        def capture():  # first of: the page finished loading, or the fallback timer (PDFs, slow pages)
            if done:
                return
            done.append(True)
            if args.scroll:
                win.view.page().runJavaScript(f"window.scrollTo(0, {args.scroll})")
            QTimer.singleShot(800, snap)  # a short pause lets KaTeX and the scroll paint

        view = getattr(win.stack.currentWidget(), "view", win.view)  # quiz and cards screens have their own web view

        def on_loaded(ok):  # the PDF viewer says it finished before it has drawn a page, so PDFs wait for the timer
            if ok and not view.url().path().lower().endswith(".pdf"):
                capture()

        view.loadFinished.connect(on_loaded)
        QTimer.singleShot(6500, capture)
    return app.exec()  # the open window's databases close with the process; every write is already committed
