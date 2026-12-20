"""Quiz screen: one question at a time, instant feedback with explanation, score at the end."""
from __future__ import annotations

import html
import random

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QRadioButton,
                               QVBoxLayout, QWidget)

from lumen.content import Course
from lumen.db import Database
from lumen.render import markdown_to_html, page
from lumen.study import Question, grade
from lumen.views import open_link, res_link
from lumen.ui.common import fit_view_height, show_html, web_view


def _answer_text(q: Question) -> str:
    if q.type == "mcq":
        return q.choices[int(q.answer)]
    if q.type == "multi":
        return "; ".join(q.choices[i] for i in q.answer)
    return " / ".join(q.answer)


class QuizWidget(QWidget):
    finished = Signal()

    def __init__(self, db: Database, course: Course, parent=None):
        super().__init__(parent)
        self.db, self.course = db, course
        self.group: QButtonGroup | None = None  # choice buttons of an mcq/multi question
        self.line: QLineEdit | None = None      # answer box of a short question
        self.questions: list[Question] = []
        self.title = ""
        self.key = None  # lesson id or ("week", n): what a resume must match
        self.i = self.score = 0
        self.checked = False
        self.feedback = False
        self.done = True  # no quiz running

        self.view = web_view(self)
        self.inputs = QVBoxLayout()
        self.progress = QLabel()
        self.btn_check = QPushButton("Check answer")
        self.btn_next = QPushButton("Next")
        self.btn_back = QPushButton("Back")
        self.btn_yes = QPushButton("Yes, I was right")
        self.btn_no = QPushButton("No")
        self.btn_check.clicked.connect(self._check)
        self.btn_next.clicked.connect(self._next)
        self.btn_back.clicked.connect(self.finished.emit)
        self.btn_yes.clicked.connect(lambda: self._record(True))
        self.btn_no.clicked.connect(lambda: self._record(False))

        buttons = QHBoxLayout()
        buttons.addWidget(self.progress, 1)
        for b in (self.btn_back, self.btn_yes, self.btn_no, self.btn_check, self.btn_next):
            buttons.addWidget(b)
        self._show_verdict_buttons(False)
        # The question+choices+buttons form one block, centered in the window rather than pinned to the
        # top with the buttons stranded at the bottom edge (a stretch on both sides keeps it compact and
        # keeps the buttons close to the choices they act on, however tall or short the window is).
        lay = QVBoxLayout(self)
        lay.addStretch(1)
        lay.addWidget(self.view)
        lay.addLayout(self.inputs)
        lay.addLayout(buttons)
        lay.addStretch(1)

        # The question is a line or two; letting the view expand would strand the choices far from the
        # question they belong to. Give it a bounded share of the height instead. (Measuring the rendered
        # content doesn't work here: the page's CSS makes its height follow the viewport, so each
        # adjustment reports a bigger size than the last.)
        self._fit_view()

    def _fit_view(self) -> None:
        if self.feedback:  # room for the verdict, the explanation and the "See:" line without scrolling inside the box
            fit_view_height(self.view, self.height(), minimum=260, maximum=520, fraction=0.5)
        else:  # while answering, stay compact so the choices sit right under the question
            fit_view_height(self.view, self.height())

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._fit_view()

    # ---------- flow ----------
    def start(self, questions: list[Question], title: str, key=None) -> None:
        """Start a quiz. A key equal to the unfinished quiz's key resumes that quiz (a replaced quiz's answers stay saved);
        no key always starts fresh."""
        if key is not None and key == self.key and self.in_progress():
            return
        self.questions, self.title, self.key = list(questions), title, key
        self.i = self.score = 0
        self.done = False
        self._show_question()

    def in_progress(self) -> bool:
        """True when the quiz has answers but isn't finished: starting the same quiz again resumes it."""
        return not self.done and (self.i > 0 or self.checked)

    def _show_question(self) -> None:
        self._clear_inputs()
        self.checked = False
        self.feedback = False
        self._fit_view()
        self._show_verdict_buttons(False)
        q = self.questions[self.i]
        self._show_progress()
        body = self._question_html()
        if q.type == "multi":
            body += "<p class='meta'>Choose all that apply.</p>"
        show_html(self.view, page(body, title=self.title, compact=True))
        if q.type in ("mcq", "multi"):
            self.group = QButtonGroup(self)
            self.group.setExclusive(q.type == "mcq")
            # a new order each time, so the position says nothing; the button id stays the choice's index in the content
            for n, c in random.sample(list(enumerate(q.choices)), len(q.choices)):
                label = c.replace("&", "&&")  # Qt reads a single & as a keyboard-shortcut marker and hides it
                w = QRadioButton(label) if q.type == "mcq" else QCheckBox(label)
                self.group.addButton(w, n)
                self.inputs.addWidget(w)
        else:
            self.line = QLineEdit()
            self.line.setPlaceholderText("Type your answer and press Enter")
            self.line.returnPressed.connect(self._check)
            self.inputs.addWidget(self.line)
            self.line.setFocus()
        self.btn_check.setEnabled(True)
        self.btn_next.setEnabled(False)
        self.btn_next.setText("Next" if self.i + 1 < len(self.questions) else "Finish")

    def _response(self):
        q = self.questions[self.i]
        if q.type == "mcq":
            return self.group.checkedId() if self.group.checkedId() >= 0 else None
        if q.type == "multi":
            return [self.group.id(b) for b in self.group.buttons() if b.isChecked()]
        return self.line.text()

    def _check(self) -> None:
        if self.checked:
            return
        q = self.questions[self.i]
        response = self._response()
        if response is None or response == [] or (q.type == "short" and not str(response).strip()):
            self.progress.setText(f"{self.title} · choose or type an answer first")
            return
        ok = grade(q, response)
        self.checked = True
        for b in self.group.buttons() if self.group else []:
            b.setEnabled(False)
        if q.type == "short":
            self.line.setEnabled(False)
        self.btn_check.setEnabled(False)
        if q.type == "short" and not ok:
            # Exact match missed, but a paraphrase may still be right: the learner decides.
            body = (self._question_html()
                    + f"<p>Your answer: <b>{html.escape(response)}</b></p>"
                    + f"<p>Accepted answer: <b>{html.escape(_answer_text(q))}</b></p><p>Was I right?</p>")
            show_html(self.view, page(body, title=self.title, compact=True))
            self._show_verdict_buttons(True)
            return
        self._record(ok)

    def _record(self, ok: bool) -> None:
        q = self.questions[self.i]
        self._show_verdict_buttons(False)
        self.score += int(ok)
        self.db.record_answer(q.lesson_id, q.id, ok)
        verdict = "<p style='color:#1a7f37;font-weight:600'>✓ Correct</p>" if ok else \
                  f"<p style='color:#cf222e;font-weight:600'>✗ Not quite. Answer: {html.escape(_answer_text(q))}</p>"
        extra = markdown_to_html(q.explain) if q.explain else ""
        if q.source and q.source.get("id") in self.course.resources:
            rid, page_no = q.source["id"], q.source.get("page")
            link = res_link(self.course, rid)
            if page_no is not None and str(page_no).isdigit():  # only a page reference gets an "open" tag here
                link += open_link(self.course, rid, page_no)
            extra += f"<p class='meta'>See: {link}{': ' + html.escape(q.source.get('scope', '')) if q.source.get('scope') else ''}</p>"
        body = self._question_html() + verdict + extra
        self.feedback = True
        self._fit_view()
        show_html(self.view, page(body, title=self.title, compact=True))
        self.btn_next.setEnabled(True)
        self._show_progress()

    def _question_html(self) -> str:
        return f"<h2>Question {self.i + 1}</h2>" + markdown_to_html(self.questions[self.i].prompt)

    def _show_progress(self) -> None:
        self.progress.setText(f"{self.title} · question {self.i + 1} of {len(self.questions)} · score {self.score}")

    def _show_verdict_buttons(self, on: bool) -> None:
        self.btn_yes.setVisible(on)
        self.btn_no.setVisible(on)
        self.btn_check.setVisible(not on)

    def _next(self) -> None:
        self.i += 1
        if self.i < len(self.questions):
            self._show_question()
            return
        self._clear_inputs()
        self.done = True
        pct = round(100 * self.score / len(self.questions))
        msg = "Great work." if pct >= 80 else "Worth reviewing the lesson and trying again later." if pct < 60 else "Good. Review what you missed."
        show_html(self.view, page(f"<h1>Quiz finished</h1><p>You scored <b>{self.score} of {len(self.questions)}</b> ({pct}%).</p><p>{msg}</p>",
                                  title=self.title, compact=True))
        self.progress.setText(f"{self.title} · finished")
        self.btn_check.setEnabled(False)
        self.btn_next.setEnabled(False)

    def _clear_inputs(self) -> None:
        while self.inputs.count():
            w = self.inputs.takeAt(0).widget()
            if w:
                w.deleteLater()
        if self.group is not None:
            self.group.deleteLater()
        self.group = None
