"""Start screen in the style of a Windows sign-in screen: one emblem tile per curriculum."""
from __future__ import annotations

from datetime import datetime
from typing import Callable

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout, QWidget

from lumen import __version__, emblem, paths, settings, themes
from lumen.content import Course, list_curricula, load_course_cached
from lumen.db import Database, local_date
from lumen.study import progress_line
from lumen.ui.settings_dialog import SettingsDialog

STYLE = """
#picker { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 %s, stop:0.55 %s, stop:1 %s); }
#clock, #date, #name, #progress { color: white; }  /* by name: a plain QLabel rule would also reach the Settings dialog */
#clock { font-size: 64px; font-weight: 300; }
#date { font-size: 20px; }
#tile { background: transparent; border: none; border-radius: 12px; }
#tile:hover, #tile:focus { background: rgba(255, 255, 255, 0.12); }
#picker QLabel#name { font-size: 22px; }
#gear { color: white; background: transparent; border: none; border-radius: 8px; font: 34px "Segoe UI Symbol"; padding: 4px 10px; }
#gear:hover, #gear:focus { background: rgba(255, 255, 255, 0.12); }
#picker QLabel#progress { font-size: 13px; color: rgba(255, 255, 255, 0.8); }
"""


def curriculum_progress(cid: str, course: Course) -> str:
    """Progress line for a tile, read from that curriculum's own database."""
    f = paths.db_path(cid)
    total = len(course.lessons)
    if not f.exists():
        return progress_line(total, 0, None, None)
    db = Database(f)
    try:
        done = len(db.completed_ids() & {l.id for l in course.lessons})
        last = db.last_completed()
        if last:
            return progress_line(total, done, course.lesson_title(last["lesson_id"]), local_date(last["completed_at"]))
        return progress_line(total, done, None, max(db.study_days(1), default=None))
    finally:
        db.close()


class CurriculumPicker(QWidget):
    def __init__(self, on_choose: Callable[[str], None]):
        super().__init__()
        self.on_choose = on_choose
        self.setObjectName("picker")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._restyle()
        self.setWindowTitle(f"Lumen {__version__}")
        self.resize(1320, 840)

        self.clock = QLabel(objectName="clock")
        self.date = QLabel(objectName="date")
        corner = QVBoxLayout()
        corner.addWidget(self.clock)
        corner.addWidget(self.date)
        self.gear = QToolButton(objectName="gear", text="\u2699\ufe0e", toolTip="Settings")  # U+FE0E: plain glyph, not the colour emoji
        self.gear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gear.clicked.connect(self._open_settings)
        top = QHBoxLayout()
        top.addLayout(corner)
        top.addStretch(1)
        top.addWidget(self.gear, alignment=Qt.AlignmentFlag.AlignTop)
        self.tiles = QHBoxLayout()
        self.tiles.setSpacing(32)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(56, 40, 56, 56)
        outer.addLayout(top)
        outer.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addLayout(self.tiles)
        row.addStretch(1)
        outer.addLayout(row)
        outer.addStretch(2)

        self._tick()
        timer = QTimer(self, interval=30_000, timeout=self._tick)
        timer.start()
        for cid in list_curricula():
            course = load_course_cached(paths.content_dir(cid))
            self.tiles.addWidget(self._tile(cid, course, curriculum_progress(cid, course)))
        if self.tiles.count():  # start on the first tile, not the gear; Tab reaches the gear after the tiles
            QWidget.setTabOrder(self.tiles.itemAt(self.tiles.count() - 1).widget(), self.gear)
            self.tiles.itemAt(0).widget().setFocus()

    def _tick(self) -> None:
        now = datetime.now()
        self.clock.setText(settings.clock_text(now, settings.load()["clock"]))
        self.date.setText(now.strftime("%A, %d %B"))

    def _restyle(self) -> None:
        self.setStyleSheet(STYLE % themes.gradient(settings.load()["theme"]))

    def _open_settings(self) -> None:
        if SettingsDialog(self).exec():
            themes.apply_qt(QApplication.instance(), settings.load()["theme"])
            self._restyle()
            self._tick()

    def _tile(self, cid: str, course: Course, progress: str) -> QPushButton:
        tile = QPushButton(objectName="tile")
        tile.setCursor(Qt.CursorShape.PointingHandCursor)
        tile.setFixedWidth(280)
        tile.setAutoDefault(True)  # Enter opens the focused tile, as Space does (Qt buttons outside dialogs ignore Enter)
        tile.clicked.connect(lambda: self.on_choose(cid))
        lay = QVBoxLayout(tile)
        lay.setContentsMargins(16, 20, 16, 20)
        avatar = QLabel(objectName="avatar", alignment=Qt.AlignmentFlag.AlignCenter)
        avatar.setPixmap(emblem.pixmap(paths.content_dir(cid), emblem.badge(course.name, course.badge), 160))
        avatar.setFixedSize(160, 160)
        lay.addWidget(avatar, alignment=Qt.AlignmentFlag.AlignHCenter)
        lay.addSpacing(12)
        for text, obj in ((course.name, "name"), (progress, "progress")):
            label = QLabel(text, objectName=obj, alignment=Qt.AlignmentFlag.AlignCenter, wordWrap=True)
            lay.addWidget(label)
        tile.setFixedHeight(lay.sizeHint().height() + 24)  # a QPushButton's own size hint ignores its layout
        return tile
