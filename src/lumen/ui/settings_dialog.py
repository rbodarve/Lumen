"""The Settings dialog behind the gear on the curriculum picker."""
from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QSpinBox

from lumen import settings, themes


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        s = self._shown = settings.load()

        self.theme = QComboBox()
        for value in themes.CHOICES:
            self.theme.addItem(themes.LABELS[value], value)
        self.theme.setCurrentIndex(self.theme.findData(s["theme"]))

        self.text_size = QSpinBox(suffix=" %", singleStep=10)
        self.text_size.setRange(*settings.RANGES["text_size"])
        self.text_size.setValue(s["text_size"])

        self.timeout = QSpinBox(suffix=" s", singleStep=5)
        self.timeout.setRange(*settings.RANGES["exercise_timeout"])
        self.timeout.setValue(s["exercise_timeout"])

        self.clock = QComboBox()
        for label, value in (("24-hour", "24"), ("12-hour", "12")):
            self.clock.addItem(label, value)
        self.clock.setCurrentIndex(self.clock.findData(s["clock"]))

        form = QFormLayout(self)
        form.addRow("Theme", self.theme)
        form.addRow("Lesson text size", self.text_size)
        form.addRow("Exercise time limit", self.timeout)
        form.addRow("Clock", self.clock)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def accept(self) -> None:
        values = {"theme": self.theme.currentData(), "text_size": self.text_size.value(),
                  "exercise_timeout": self.timeout.value(), "clock": self.clock.currentData()}
        # only what the user changed: if the file was locked when the dialog opened, the rest shows defaults, not their values
        settings.save({**settings.load(), **{k: v for k, v in values.items() if v != self._shown[k]}})
        super().accept()
