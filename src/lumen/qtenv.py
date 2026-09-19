"""Qt settings for WSL. Must run BEFORE anything imports PySide6.

- Wayland: WSLg provides it; Qt's X11 plugin would need the system library libxcb-cursor0 (not installed).
- No GPU for Chromium inside WSL: software rendering is fine for text and keeps the log quiet.

(Until 2026-09-19 this also overrode Qt's plugin/helper paths, because conda's PyQt 6.9 in datasci shipped a
qt6.conf that redirected them. That package was removed from datasci, so the overrides are no longer needed.)
"""
import os


def configure() -> None:
    if os.environ.get("WAYLAND_DISPLAY") and "QT_QPA_PLATFORM" not in os.environ:
        os.environ["QT_QPA_PLATFORM"] = "wayland"
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu")
