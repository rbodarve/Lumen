"""App-wide settings: the gear on the curriculum picker."""
import json
from datetime import datetime

from lumen import emblem, settings, themes
from qt_helpers import wait_for


def test_defaults_when_no_file():
    assert settings.load() == settings.DEFAULTS


def test_save_and_load_round_trip():
    s = dict(settings.DEFAULTS, theme="dark", text_size=120, exercise_timeout=45, clock="12")
    settings.save(s)
    assert settings.load() == s
    assert json.loads(settings.FILE.read_text(encoding="utf-8"))["text_size"] == 120


def test_unknown_or_bad_values_fall_back_to_defaults():
    settings.FILE.parent.mkdir(parents=True, exist_ok=True)
    settings.FILE.write_text('{"theme": "purple", "text_size": "big", "old_key": 1}', encoding="utf-8")
    assert settings.load() == settings.DEFAULTS


def test_a_failed_read_is_retried(monkeypatch):
    """A locked file gives the defaults once; the next load reads the real values again."""
    s = dict(settings.DEFAULTS, theme="dark", text_size=120)
    settings.save(s)

    def locked(*a, **k):
        raise PermissionError
    with monkeypatch.context() as m:
        m.setattr(type(settings.FILE), "read_text", locked)
        assert settings.load() == settings.DEFAULTS
    assert settings.load() == s


def test_metallic_is_the_default_theme():
    assert settings.DEFAULTS["theme"] == "metallic" == themes.CHOICES[0]


def test_every_theme_colours_the_page():
    page = "<!doctype html>\n<html><head><link rel=\"stylesheet\" href=\"lumen.css\"></head><body></body></html>"
    assert settings.themed(page, "system") == page
    for name, (_, dark, colours, _) in themes.THEMES.items():
        out = settings.themed(page, name)
        assert out.index("lumen.css") < out.index(f"--bg: {colours['base']}") < out.index("</head>"), name
        assert (".highlight" in out) == dark, name  # dark themes keep code blocks a light card


def test_picker_gradients_stay_dark_for_white_text():
    from PySide6.QtGui import QColor
    for name in themes.CHOICES:
        assert all(QColor(c).lightness() < 128 for c in themes.gradient(name)), name


def test_apply_qt_sets_and_restores_the_palette(app):
    from PySide6.QtGui import QPalette
    before = app.palette().color(QPalette.ColorRole.Window).name()
    themes.apply_qt(app, "earth")
    assert app.palette().color(QPalette.ColorRole.Window).name() == themes.THEMES["earth"][2]["window"]
    themes.apply_qt(app, "system")
    assert app.palette().color(QPalette.ColorRole.Window).name() == before


def test_badges():
    assert emblem.badge("NU Computer Science") == "NC"
    assert emblem.badge("DeepLearning.AI", "dl") == "DL"
    assert emblem.badge("Statistics") == "S"


def test_every_curriculum_has_its_emblem_file(app, courses):
    from PySide6.QtGui import QImage

    from lumen import paths
    for cid, course in courses.items():
        f = paths.content_dir(cid) / "emblem.png"
        assert f.exists(), f"{cid}: run tools/make_emblems.py"
        assert QImage(str(f)).size().width() == 512
        assert len(emblem.badge(course.name, course.badge)) == 2


def test_missing_emblem_is_drawn(app, tmp_path):
    pm = emblem.pixmap(tmp_path, "XY", 64)
    assert pm.width() == 64 and not pm.isNull()


def test_clock_formats():
    t = datetime(2026, 12, 13, 14, 5)
    assert settings.clock_text(t, "24") == "14:05"
    assert settings.clock_text(t, "12") == "2:05 PM"


def test_show_html_applies_text_size(app):
    from lumen.ui.common import show_html, web_view
    settings.save(dict(settings.DEFAULTS, text_size=130))
    v = web_view()
    show_html(v, "<html><body>x</body></html>")
    assert abs(v.zoomFactor() - 1.3) < 1e-9


def test_gear_opens_dialog_and_saves(app, monkeypatch):
    from PySide6.QtWidgets import QDialog

    from lumen.ui import picker as picker_mod
    from lumen.ui.settings_dialog import SettingsDialog

    def fake_exec(dlg):
        dlg.theme.setCurrentIndex(dlg.theme.findData("earth"))
        dlg.text_size.setValue(90)
        dlg.timeout.setValue(60)
        dlg.clock.setCurrentIndex(dlg.clock.findData("12"))
        dlg.accept()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(SettingsDialog, "exec", fake_exec)
    p = picker_mod.CurriculumPicker(lambda cid: None)
    p.gear.click()
    assert settings.load() == {"theme": "earth", "text_size": 90, "exercise_timeout": 60, "clock": "12"}
    assert p.clock.text().endswith(("AM", "PM"))
    assert themes.THEMES["earth"][3][0] in p.styleSheet()
    p.close()
    themes.apply_qt(app, "system")


def test_exercise_check_uses_time_limit(win, monkeypatch):
    from lumen import checker
    seen = {}

    def fake_run(path, checks, timeout=checker.TIMEOUT_S):
        seen["timeout"] = timeout
        return {"passed": 0, "total": 1, "results": [], "error": None}

    monkeypatch.setattr(checker, "run_checks", fake_run)
    settings.save(dict(settings.DEFAULTS, exercise_timeout=75))
    lesson = next(l for l in win.course.lessons if l.exercises)
    win._exercise_action("excheck", lesson.id, lesson.exercises[0].id, None)
    assert wait_for(lambda: not win._checking) and seen["timeout"] == 75


def test_running_checks_does_not_freeze_the_window(win, monkeypatch):
    """A slow check runs in the background: the click returns at once, and the run is saved when it ends."""
    import time
    from lumen import checker
    from lumen.content import exercise_key

    def slow_run(path, checks, timeout=checker.TIMEOUT_S):
        time.sleep(1.0)
        return {"passed": 1, "total": 1, "results": [], "error": None}

    monkeypatch.setattr(checker, "run_checks", slow_run)
    lesson = next(l for l in win.course.lessons if l.exercises)
    key = exercise_key(lesson, lesson.exercises[0])
    win.open_lesson(lesson.id)
    t0 = time.monotonic()
    win._exercise_action("excheck", lesson.id, lesson.exercises[0].id, None)
    assert time.monotonic() - t0 < 0.5, "the click waited for the checks"
    from PySide6.QtCore import QUrl
    win._on_link(QUrl(f"lumen:resource?id={next(iter(win.course.resources))}"))  # moves on to a source card meanwhile
    assert wait_for(lambda: not win._checking, 5000) and key in win.db.latest_runs()
    assert win._lesson_shown is None, "the finished run pulled the learner back to the lesson"


def test_a_checker_that_raises_does_not_lock_the_check_button(win, monkeypatch):
    from lumen import checker
    from lumen.content import exercise_key

    def broken_run(path, checks, timeout=checker.TIMEOUT_S):
        raise OSError("no python")

    monkeypatch.setattr(checker, "run_checks", broken_run)
    lesson = next(l for l in win.course.lessons if l.exercises)
    key = exercise_key(lesson, lesson.exercises[0])
    win._exercise_action("excheck", lesson.id, lesson.exercises[0].id, None)
    assert wait_for(lambda: not win._checking, 5000), "the window still thinks checks are running"
    assert "no python" in win.db.latest_runs()[key]["details"]


def test_dialog_opened_while_the_file_is_locked_keeps_the_other_values(app, monkeypatch):
    """The dialog then shows defaults; OK saves only what the user changed in it."""
    from lumen.ui.settings_dialog import SettingsDialog
    s = dict(settings.DEFAULTS, theme="dark", text_size=120, exercise_timeout=45, clock="12")
    settings.save(s)

    def locked(*a, **k):
        raise PermissionError
    with monkeypatch.context() as m:
        m.setattr(type(settings.FILE), "read_text", locked)
        dlg = SettingsDialog()
    dlg.text_size.setValue(90)
    dlg.accept()
    assert settings.load() == dict(s, text_size=90)


def test_settings_labels_use_the_theme_text_colour(app):
    """The picker's white text must not reach the dialog opened on top of it."""
    from PySide6.QtWidgets import QLabel

    from lumen.ui.picker import CurriculumPicker
    from lumen.ui.settings_dialog import SettingsDialog
    themes.apply_qt(app, "metallic")
    p = CurriculumPicker(lambda cid: None)
    p.show()
    dlg = SettingsDialog(p)
    dlg.show()
    colours = {w.text(): w.palette().color(w.foregroundRole()).name() for w in dlg.findChildren(QLabel)}
    clock = p.clock.palette().color(p.clock.foregroundRole()).name()
    dlg.close()
    p.close()
    themes.apply_qt(app, "system")
    assert colours and set(colours.values()) == {themes.THEMES["metallic"][2]["text"]}, colours
    assert clock == "#ffffff"


def _contrast(fg, bg):
    from PySide6.QtGui import QColor

    def lum(c):
        ch = [v / 255 for v in (c.red(), c.green(), c.blue())]
        ch = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    a, b = sorted((lum(QColor(fg)), lum(QColor(bg))), reverse=True)
    return (a + 0.05) / (b + 0.05)


def test_picker_progress_text_is_readable_on_every_theme():
    import re

    from PySide6.QtGui import QColor

    from lumen.ui import picker
    alpha = float(re.search(r"#picker QLabel#progress \{[^}]*rgba\(255, 255, 255, ([\d.]+)\)", picker.STYLE).group(1))
    for name in themes.CHOICES:
        for stop in themes.gradient(name):
            bg = QColor(stop)
            fg = QColor(*(round(alpha * 255 + (1 - alpha) * v) for v in (bg.red(), bg.green(), bg.blue())))
            assert _contrast(fg, bg) >= 4.5, (name, stop, round(_contrast(fg, bg), 2))


def test_enter_opens_the_focused_tile(app):
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent

    from lumen.ui.picker import CurriculumPicker
    chosen = []
    p = CurriculumPicker(chosen.append)
    tile = p.tiles.itemAt(0).widget()
    for key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
        app.sendEvent(tile, QKeyEvent(QEvent.Type.KeyPress, key, Qt.KeyboardModifier.NoModifier))
    assert len(chosen) == 2
    p.close()
