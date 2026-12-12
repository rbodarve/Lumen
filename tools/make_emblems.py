"""Save each curriculum's emblem as content/<id>/emblem.png (512 x 512, transparent).

Run after adding a curriculum (set `badge: XY` in its curriculum.yaml to choose the letters):
    PYTHONPATH=src conda run -n datasci python tools/make_emblems.py [curriculum-id ...]"""
import sys

from PySide6.QtGui import QGuiApplication

from lumen import emblem, paths
from lumen.content import list_curricula, load_course

app = QGuiApplication([])  # fonts need a running Qt application
for cid in sys.argv[1:] or list_curricula():
    course = load_course(paths.content_dir(cid))
    letters = emblem.badge(course.name, course.badge)
    out = paths.content_dir(cid) / "emblem.png"
    emblem.draw(letters).save(str(out))
    print(f"{cid}: {letters} -> {out}")
