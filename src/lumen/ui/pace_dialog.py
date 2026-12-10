"""Set your study pace: start date, number of weeks, study days per week."""
from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QLabel, QSpinBox

from lumen.db import Database

DEFAULT_DAYS_PER_WEEK = "6"


def pace_settings(db: Database, course_weeks: int) -> tuple[date, int, int]:
    """course_weeks (the curriculum's week count) is the plan length until the learner sets one."""
    start = db.get_setting("start_date")
    if not start:  # first run: start today
        start = date.today().isoformat()
        db.set_setting("start_date", start)
    return (date.fromisoformat(start), int(db.get_setting("total_weeks", str(course_weeks))),
            int(db.get_setting("days_per_week", DEFAULT_DAYS_PER_WEEK)))


class PaceDialog(QDialog):
    def __init__(self, db: Database, course_weeks: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Study pace")
        start, weeks, days = pace_settings(db, course_weeks)
        self.start = QDateEdit(QDate(start.year, start.month, start.day))
        self.start.setCalendarPopup(True)
        self.weeks = QSpinBox(minimum=4, maximum=40, value=weeks)
        self.days = QSpinBox(minimum=1, maximum=7, value=days)
        form = QFormLayout(self)
        form.addRow(QLabel("Lumen compares where you are with where this pace would put you."))
        form.addRow("Start date", self.start)
        form.addRow("Weeks for the course", self.weeks)
        form.addRow("Study days per week", self.days)
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(self._save)
        box.rejected.connect(self.reject)
        form.addRow(box)

    def _save(self) -> None:
        d = self.start.date()
        self.db.set_setting("start_date", date(d.year(), d.month(), d.day()).isoformat())
        self.db.set_setting("total_weeks", str(self.weeks.value()))
        self.db.set_setting("days_per_week", str(self.days.value()))
        self.accept()
