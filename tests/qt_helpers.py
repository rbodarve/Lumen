"""Helpers shared by the Qt tests."""


def wait_for(cond, ms=5000):
    """Run the Qt event loop until cond() is true or ms pass; return cond()."""
    from PySide6.QtCore import QEventLoop, QTimer
    for _ in range(ms // 50):
        if cond():
            return True
        loop = QEventLoop()
        QTimer.singleShot(50, loop.quit)
        loop.exec()
    return cond()


def page_text(win):
    box = {}
    win.view.page().toPlainText(lambda t: box.setdefault("t", t))
    wait_for(lambda: "t" in box)
    return box.get("t", "")


def answer_first_question(win):
    win._select_lesson(next(l for l in win.course.lessons if len(l.questions) >= 2).id)
    win.act_quiz.trigger()
    q = win.quiz.questions[0]
    win.quiz.group.button(int(q.answer) if q.type == "mcq" else q.answer[0]).setChecked(True)
    win.quiz._check()


def switch(win):
    """Trigger File > Switch curriculum."""
    menu = win.menuBar().actions()[0].menu()
    next(a for a in menu.actions() if a.text().startswith("Switch curriculum")).trigger()
