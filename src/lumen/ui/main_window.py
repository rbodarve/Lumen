"""Main window: course map (left) + page / quiz / flashcards (right)."""
from __future__ import annotations

import argparse
import sys
from datetime import date

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QApplication, QInputDialog, QLabel, QMainWindow, QMessageBox, QSplitter, QStackedWidget,
                               QToolBar, QTreeWidget, QTreeWidgetItem)

from lumen import __version__, paths, views
from lumen.content import Course, load_course
from lumen.db import Database
from lumen.study import actual_week, expected_week, pace_message, streak, week_quiz
from lumen.ui.cards_widget import CardsWidget
from lumen.ui.common import show_html, web_view
from lumen.ui.pace_dialog import PaceDialog, pace_settings
from lumen.ui.quiz_widget import QuizWidget

ROLE_KIND, ROLE_ID = Qt.ItemDataRole.UserRole, Qt.ItemDataRole.UserRole + 1
TICK_SECONDS = 60  # study time is counted in 1-minute steps while the window is active


class MainWindow(QMainWindow):
    def __init__(self, course: Course, db: Database):
        super().__init__()
        self.course, self.db = course, db
        self.current_lesson: str | None = None
        self.current_week: int | None = None
        self.setWindowTitle(f"Lumen {__version__}")
        self.resize(1280, 820)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setMinimumWidth(300)
        self.tree.itemSelectionChanged.connect(self._on_select)

        self.view = web_view()
        self.quiz = QuizWidget(db, course.resources)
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
        split.setSizes([330, 950])
        self.setCentralWidget(split)

        bar = QToolBar("Study")
        bar.setMovable(False)
        self.addToolBar(bar)
        self.act_home = QAction("Home", self, triggered=self.show_home)
        self.act_complete = QAction("Mark complete", self, checkable=True, shortcut=QKeySequence("Ctrl+D"))
        self.act_complete.toggled.connect(self._toggle_complete)
        self.act_verified = QAction("Verified ✓", self, checkable=True)
        self.act_verified.setToolTip("Tick once you've checked this lesson against its sources")
        self.act_verified.toggled.connect(self._toggle_verified)
        self.act_report = QAction("Report a problem…", self, triggered=self._report)
        self.act_quiz = QAction("Take quiz", self, triggered=self._start_quiz, shortcut=QKeySequence("Ctrl+Q"))
        self.act_cards = QAction("Review cards", self, triggered=self._start_cards, shortcut=QKeySequence("Ctrl+R"))
        for a in (self.act_home, None, self.act_complete, self.act_verified, self.act_report, None, self.act_quiz, self.act_cards):
            bar.addSeparator() if a is None else bar.addAction(a)
        menu = self.menuBar().addMenu("Study")
        menu.addAction(QAction("Set pace…", self, triggered=self._set_pace))
        self.status = QLabel()
        self.statusBar().addPermanentWidget(self.status)

        self._activate_cards()
        self._build_tree()
        self._set_context(None, None)
        self.show_home()

        self.timer = QTimer(self, interval=TICK_SECONDS * 1000, timeout=self._tick)
        self.timer.start()

    # ---------- home ----------
    def stats(self) -> dict:
        today = date.today()
        start, total_weeks, per_week = pace_settings(self.db)
        done = self.db.completed_ids()
        exp = expected_week(start, today, per_week, total_weeks)
        act = actual_week([[l.id for l in w.lessons] for w in self.course.weeks], done)
        days = {date.fromisoformat(d) for d in self.db.study_days()}
        return {"expected_week": exp, "actual_week": act, "pace": pace_message(exp, act, per_week),
                "streak": streak(days, today), "minutes_today": self.db.seconds_on(today.isoformat()) // 60,
                "cards_due": len(self.db.due_cards(today.isoformat())), "start": start.isoformat(),
                "total_weeks": total_weeks, "days_per_week": per_week, "open_reports": len(self.db.open_error_reports())}

    def show_home(self) -> None:
        self.tree.clearSelection()
        self._set_context(None, None)
        self.stack.setCurrentWidget(self.view)
        show_html(self.view, views.welcome_page(self.course, self.db.completed_ids(), self.stats()))

    # ---------- tree ----------
    def _build_tree(self) -> None:
        self.tree.blockSignals(True)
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
        self.tree.blockSignals(False)
        total = len(self.course.lessons)
        self.status.setText(f"{len(done & {l.id for l in self.course.lessons})} of {total} lessons completed")
        self._update_card_count()

    def _on_select(self) -> None:
        items = self.tree.selectedItems()
        if not items:
            return
        kind, ident = items[0].data(0, ROLE_KIND), items[0].data(0, ROLE_ID)
        self.stack.setCurrentWidget(self.view)
        if kind == "lesson":
            self.open_lesson(ident)
        elif kind == "week":
            week = next(w for w in self.course.weeks if w.number == ident)
            self._set_context(None, week.number)
            show_html(self.view, views.week_page(self.course, week, self.db.completed_ids()))

    # ---------- lessons ----------
    def open_lesson(self, lesson_id: str) -> None:
        lesson = self.course.lesson(lesson_id)
        if not lesson:
            return
        self.db.mark_started(lesson_id)
        self._set_context(lesson_id, lesson.week)
        show_html(self.view, views.lesson_page(self.course, lesson, lesson_id in self.db.completed_ids(),
                                               lesson_id in self.db.verified_ids()))

    def _set_context(self, lesson_id: str | None, week: int | None) -> None:
        self.current_lesson, self.current_week = lesson_id, week
        for a in (self.act_complete, self.act_verified, self.act_report):
            a.setEnabled(lesson_id is not None)
        for a, ids in ((self.act_complete, self.db.completed_ids()), (self.act_verified, self.db.verified_ids())):
            a.blockSignals(True)
            a.setChecked(lesson_id in ids if lesson_id else False)
            a.blockSignals(False)
        qs = self._quiz_questions()
        self.act_quiz.setEnabled(bool(qs))
        self.act_quiz.setText("Take week quiz" if lesson_id is None and week else "Take quiz")

    def _toggle_complete(self, checked: bool) -> None:
        if self.current_lesson:
            self.db.set_completed(self.current_lesson, checked)
            self._activate_cards()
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

    def _back_to_page(self) -> None:
        self.stack.setCurrentWidget(self.view)
        if self.current_lesson:
            self.open_lesson(self.current_lesson)
        else:
            self.show_home()

    # ---------- quizzes ----------
    def _quiz_questions(self):
        if self.current_lesson:
            lesson = self.course.lesson(self.current_lesson)
            return lesson.questions if lesson else []
        if self.current_week:
            week = next(w for w in self.course.weeks if w.number == self.current_week)
            return week_quiz([q for l in week.lessons for q in l.questions])
        return []

    def _start_quiz(self) -> None:
        qs = self._quiz_questions()
        if not qs:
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

    def _update_card_count(self) -> None:
        n = len(self.db.due_cards(date.today().isoformat()))
        self.act_cards.setText(f"Review cards ({n})")

    def _start_cards(self) -> None:
        by_key = {c.key: c for l in self.course.lessons for c in l.cards}
        due = [by_key[r["card_id"]] for r in self.db.due_cards(date.today().isoformat()) if r["card_id"] in by_key]
        self.cards.start(due)
        self.stack.setCurrentWidget(self.cards)

    # ---------- pace + time ----------
    def _set_pace(self) -> None:
        if PaceDialog(self.db, self).exec():
            if not self.current_lesson and not self.current_week:
                self.show_home()

    def _tick(self) -> None:
        if self.isActiveWindow() and not self.isMinimized():
            self.db.add_study_time(date.today().isoformat(), TICK_SECONDS, self.current_lesson)


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lumen")
    parser.add_argument("--open", help="lesson id to open at start")
    parser.add_argument("--screenshot", help="save a PNG of the window after loading, then quit (for testing)")
    parser.add_argument("--scroll", type=int, default=0, help="with --screenshot: scroll the page down this many pixels first")
    parser.add_argument("--db", help="use this database file instead of data/lumen.db (for testing)")
    parser.add_argument("--action", choices=["quiz", "cards", "week"], help="with --screenshot: open this screen first")
    args, qt_args = parser.parse_known_args(argv if argv is not None else sys.argv[1:])
    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("Lumen")
    course = load_course()
    db = Database(args.db or paths.DB_PATH)
    win = MainWindow(course, db)
    win.show()
    if args.open:
        win._select_lesson(args.open)
    if args.action == "quiz":
        win._start_quiz()
    elif args.action == "cards":
        win._start_cards()
    elif args.action == "week" and win.course.weeks:
        win.tree.setCurrentItem(win.tree.topLevelItem(0))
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
