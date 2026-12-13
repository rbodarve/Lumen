"""Quiz and flashcard widgets."""
import pytest

pytest.importorskip("PySide6.QtWidgets")
from lumen.db import Database
from lumen.study import Card, Question


def test_quiz_feedback_box_has_room(win):
    win.resize(1320, 840)
    win.show()
    win._select_lesson(win.course.lessons[0].id)
    win.act_quiz.trigger()
    quiz, compact = win.quiz, win.quiz.view.height()
    q = quiz.questions[0]
    quiz.group.button(int(q.answer) if q.type == "mcq" else q.answer[0]).setChecked(True)
    quiz._check()
    assert quiz.view.height() > compact + 80  # feedback: explanation + "See:" source fit without inner scrolling
    quiz._next()
    assert quiz.view.height() == compact  # next question: compact again, choices close to it


def test_card_grade_buttons_reset_for_next_card(win):
    lesson = next(l for l in win.course.lessons if len(l.cards) >= 2)
    win._select_lesson(lesson.id)
    win.act_complete.trigger()  # activates the lesson's cards
    win.cards.start(win._due_cards())
    win.cards._reveal()
    win.cards.grade_buttons["good"].click()
    assert [b.text() for b in win.cards.grade_buttons.values()] == ["Again", "Hard", "Good", "Easy"]
    assert "this session" in win.cards.progress.text()


def test_quiz_choices_sit_near_the_question(app, win):
    """The question view must not eat the spare height, stranding the choices at the window bottom."""
    win.resize(1400, 900)
    win._select_lesson("w01-04-loops")
    win.act_quiz.trigger()
    quiz = win.quiz

    assert 200 <= quiz.view.height() <= 340, quiz.view.height()
    assert quiz.view.height() < quiz.height() * 0.5, "the question view is still taking most of the screen"

    win.resize(1000, 600)  # the bound follows the window down
    app.processEvents()
    assert quiz.view.height() <= 340


def test_ampersand_in_quiz_choice_is_shown_not_a_shortcut(course, app, tmp_path):
    from lumen.ui.quiz_widget import QuizWidget
    qw = QuizWidget(Database(tmp_path / "t.db"), course)
    qw.start([Question("q", "L", "mcq", "Which?", ["a & b", "a and b"], 0)], "T")
    buttons = qw.group.buttons()
    assert all(b.shortcut().isEmpty() for b in buttons)
    assert qw.group.button(0).text().replace("&&", "&") == "a & b"


def test_card_counter_counts_cards_not_repeats(app, tmp_path):
    from lumen.ui.cards_widget import CardsWidget
    db = Database(tmp_path / "t.db")
    cards = [Card("c1", "L", "f1", "b1"), Card("c2", "L", "f2", "b2")]
    db.activate_cards({"L": [c.key for c in cards]}, "2026-01-01")
    cw = CardsWidget(db)
    cw.start(cards)
    for grade in ("again", "good", "good"):  # c1 missed, c2, then c1 again
        cw._reveal()
        cw._grade(grade)
    assert not cw.queue
    assert len(cw.seen) == 2


def test_choices_are_shuffled_and_still_graded_by_content(course, app, tmp_path):
    """The content files put the right answer at B most of the time; the screen must not."""
    from lumen.ui.quiz_widget import QuizWidget
    qw = QuizWidget(Database(tmp_path / "t.db"), course)
    q = Question("q", "L", "mcq", "Which?", ["w0", "right", "w2", "w3"], 1)
    places = set()
    for _ in range(60):
        qw.start([q], "T")
        shown = [qw.inputs.itemAt(i).widget() for i in range(qw.inputs.count())]
        assert sorted(b.text() for b in shown) == sorted(q.choices)
        right = next(b for b in shown if b.text() == "right")
        places.add(shown.index(right))
        right.setChecked(True)
        qw._check()
        assert qw.score == 1
    assert places == {0, 1, 2, 3}
