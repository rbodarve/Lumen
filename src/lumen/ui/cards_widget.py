"""Flashcard review: show front, reveal back, grade Again/Hard/Good/Easy (SM-2 scheduling)."""
from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from lumen.db import Database
from lumen.render import markdown_to_html, page
from lumen.study import GRADES, Card, sm2
from lumen.ui.common import fit_view_height, show_html, web_view


def _days(n: int) -> str:
    return "1 day" if n == 1 else f"{n} days"


class CardsWidget(QWidget):
    finished = Signal()
    reviewed = Signal()

    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.queue: list[Card] = []
        self.seen: set[str] = set()  # cards graded this session; a repeat after "Again" counts once
        self.relearn: set[str] = set()

        self.view = web_view(self)
        self.progress = QLabel()
        self.btn_show = QPushButton("Show answer")
        self.btn_show.clicked.connect(self._reveal)
        self.btn_back = QPushButton("Back")
        self.btn_back.clicked.connect(self.finished.emit)
        self.grade_buttons = {}
        row = QHBoxLayout()
        row.addWidget(self.progress, 1)
        row.addWidget(self.btn_back)
        row.addWidget(self.btn_show)
        for name in GRADES:
            b = QPushButton(name.capitalize())
            b.clicked.connect(lambda _=False, n=name: self._grade(n))
            self.grade_buttons[name] = b
            row.addWidget(b)
        # Centered as one block (view + buttons), same reasoning as QuizWidget: a card is a few lines of
        # text, so letting the view fill the window strands the grading buttons far below it.
        lay = QVBoxLayout(self)
        lay.addStretch(1)
        lay.addWidget(self.view)
        lay.addLayout(row)
        lay.addStretch(1)
        self._fit_view()

    def _fit_view(self) -> None:
        fit_view_height(self.view, self.height(), minimum=220, maximum=420, fraction=0.4)

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._fit_view()

    def start(self, cards: list[Card]) -> None:
        self.queue, self.relearn, self.seen = list(cards), set(), set()
        self._show_front()

    def _card_html(self, c: Card, back: bool) -> str:
        body = "<h2>Question</h2>" + markdown_to_html(c.front)
        if back:
            body += "<hr><h2>Answer</h2>" + markdown_to_html(c.back)
        return page(body, title="Flashcards", compact=True)

    def _show_front(self) -> None:
        if not self.queue:
            if self.seen:
                body = (f"<h1>All done for now</h1><p>You reviewed {len(self.seen)} card(s). "
                        "Come back when more are due.</p>")
            else:  # nothing was due in the first place: say why, rather than implying you just finished
                body = ("<h1>No cards due</h1><p>A lesson's flashcards join your review schedule when you "
                        "<b>mark the lesson complete</b> (Ctrl+D). After that they come back on the "
                        "spaced-repetition schedule: a day later, then a few days, then weeks.</p>")
            show_html(self.view, page(body, title="Flashcards", compact=True))
            self.progress.setText("No cards due")
            self.btn_show.setEnabled(False)
            for b in self.grade_buttons.values():
                b.setEnabled(False)
            return
        c = self.queue[0]
        show_html(self.view, self._card_html(c, back=False))
        # "this session": a card you missed comes back once more here, though it is no longer due in the toolbar count
        self.progress.setText(f"{len(self.queue)} left this session · {len(self.seen)} reviewed")
        self.btn_show.setEnabled(True)
        for name, b in self.grade_buttons.items():
            b.setText(name.capitalize())  # the intervals belong to the previous card until you reveal this one
            b.setEnabled(False)

    def _reveal(self) -> None:
        c = self.queue[0]
        show_html(self.view, self._card_html(c, back=True))
        state = self.db.card_state(c.key)
        for name, q in GRADES.items():  # show what each button would schedule
            _, interval, _ = sm2(state["ease"], state["interval_days"], state["repetitions"], q)
            self.grade_buttons[name].setText(f"{name.capitalize()} ({_days(interval)})")
            self.grade_buttons[name].setEnabled(True)
        self.btn_show.setEnabled(False)

    def _grade(self, name: str) -> None:
        c = self.queue.pop(0)
        q = GRADES[name]
        state = self.db.card_state(c.key)
        ease, interval, reps = sm2(state["ease"], state["interval_days"], state["repetitions"], q)
        self.db.save_review(c.key, q, ease, interval, reps, (date.today() + timedelta(days=interval)).isoformat())
        if q < 3 and c.key not in self.relearn:  # missed: see it once more in this session
            self.relearn.add(c.key)
            self.queue.append(c)
        self.seen.add(c.key)
        self.reviewed.emit()
        self._show_front()
