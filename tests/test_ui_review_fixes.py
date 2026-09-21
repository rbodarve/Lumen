"""Fixes from the UI/UX review (2026-09-21)."""
import os

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"  # must be set before Qt starts
from lumen import qtenv  # noqa: E402

qtenv.configure()
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from lumen.content import load_course  # noqa: E402
from lumen.db import Database  # noqa: E402
from lumen.search import SearchIndex, plain_text  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_plain_text_strips_markdown_for_snippets():
    md = ("## The problem it solves\n"
          "Attention takes a **weighted average**, with `weights` from the content.\n"
          "| $T$ | Resulting distribution |\n|---|---|\n| 0.7 | balanced |\n"
          "- a bullet\n"
          "See [the post](https://example.com/x).\n")
    out = plain_text(md)
    for noise in ("##", "**", "`", "|---|", "$", "](http"):
        assert noise not in out, f"{noise!r} survived: {out!r}"
    # the words themselves must remain, or search would stop matching them
    for word in ("problem", "weighted", "average", "weights", "balanced", "bullet", "the post"):
        assert word in out, f"{word!r} was lost: {out!r}"


def test_lesson_snippets_have_no_markdown(tmp_path):
    si = SearchIndex(tmp_path / "s.db")
    si.index_course(load_course())
    hits = [h for h in si.search("attention") if h["kind"] == "lesson"]
    assert hits, "expected lesson hits for 'attention'"
    for h in hits[:8]:
        text = h["snippet"].replace("\x02", "").replace("\x03", "")
        assert "**" not in text and "##" not in text, f"markdown in snippet: {text!r}"
    si.close()


def test_quiz_choices_sit_near_the_question(app, tmp_path):
    """The question view must not eat the spare height, stranding the choices at the window bottom."""
    from lumen.ui.main_window import MainWindow
    course = load_course()
    db = Database(tmp_path / "t.db")
    si = SearchIndex(tmp_path / "s.db")
    si.index_course(course)
    win = MainWindow(course, db, si)
    win.resize(1400, 900)
    win._select_lesson("w01-04-loops")
    win.act_quiz.trigger()
    quiz = win.quiz

    assert 200 <= quiz.view.height() <= 340, quiz.view.height()
    assert quiz.view.height() < quiz.height() * 0.5, "the question view is still taking most of the screen"

    win.resize(1000, 600)  # the bound follows the window down
    app.processEvents()
    assert quiz.view.height() <= 340

    win.close()
    db.close()
    si.close()
