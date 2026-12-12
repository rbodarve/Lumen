"""Curriculum emblems: two bold letters across a broken metal ring, on a transparent background.

tools/make_emblems.py saves one per curriculum as content/<id>/emblem.png; the picker tile and the window
icon load that image. A curriculum without the file gets the same drawing made on the fly."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QFont, QImage, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap)

GAP_DEGREES = 70  # the ring's opening, centred on the right


def badge(name: str, explicit: str = "") -> str:
    """Two letters for a curriculum: its `badge:` from curriculum.yaml, else the first letters of two words."""
    if explicit:
        return explicit[:2].upper()
    words = [w for w in name.replace("/", " ").replace(".", " ").split() if w[0].isalnum()]
    letters = "".join(w[0] for w in words[:2]) or name[:2]
    return letters.upper()


def draw(letters: str, size: int = 512) -> QImage:
    img = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    s = size / 512
    centre = QPointF(size / 2, size / 2)

    # the ring: a thick arc with a gap on the right, brushed-steel conical gradient, dark rim
    ring = QPainterPath()
    outer, inner = QRectF(28 * s, 28 * s, 456 * s, 456 * s), QRectF(92 * s, 92 * s, 328 * s, 328 * s)
    start, span = GAP_DEGREES / 2, 360 - GAP_DEGREES
    ring.arcMoveTo(outer, start)
    ring.arcTo(outer, start, span)
    ring.arcTo(inner, start + span, -span)
    ring.closeSubpath()
    steel = QConicalGradient(centre, 90)
    for at, col in ((0, "#f4f6f8"), (0.18, "#8a949e"), (0.35, "#e6eaee"), (0.55, "#6b747d"),
                    (0.75, "#dfe4e8"), (0.9, "#7d8791"), (1, "#f4f6f8")):
        steel.setColorAt(at, QColor(col))
    p.setPen(QPen(QColor("#1d2228"), 6 * s))
    p.setBrush(QBrush(steel))
    p.drawPath(ring)

    # the letters: heavy, slightly condensed, crossing the ring's gap; light-to-steel fill with a dark outline
    font = QFont("Segoe UI", 1)
    font.setWeight(QFont.Weight.Black)
    font.setPixelSize(int(230 * s if len(letters) > 1 else 300 * s))
    font.setStretch(88)
    text = QPainterPath()
    text.addText(0, 0, font, letters)
    box = text.boundingRect()
    text.translate(centre.x() - box.center().x() + 34 * s, centre.y() - box.center().y())
    fill = QLinearGradient(0, centre.y() - box.height() / 2, 0, centre.y() + box.height() / 2)
    fill.setColorAt(0, QColor("#ffffff"))
    fill.setColorAt(0.5, QColor("#c9d0d6"))
    fill.setColorAt(1, QColor("#8f99a3"))
    p.setPen(QPen(QColor("#151a1f"), 12 * s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(text)  # thick dark outline first, so the fill sits on top of it
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(fill))
    p.drawPath(text)
    p.end()
    return img


def pixmap(content_dir: Path, letters: str, size: int) -> QPixmap:
    """The curriculum's emblem.png scaled to size, or the drawing made now if the file is missing."""
    f = content_dir / "emblem.png"
    img = QImage(str(f)) if f.exists() else draw(letters)
    return QPixmap.fromImage(img.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation))
