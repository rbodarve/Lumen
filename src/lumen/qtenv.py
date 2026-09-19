"""Point Qt at PySide6's own files. Must run BEFORE anything imports PySide6.

The datasci env also contains conda's PyQt 6.9, whose qt.conf redirects Qt's plugin, helper-process
and resource paths to a different Qt build, so PySide6 fails with "no Qt platform plugin". We set
every relevant path explicitly. On WSL we use Wayland: the X11 plugin needs libxcb-cursor0, which
isn't installed (installing it needs sudo).
"""
import importlib.util
import os
from pathlib import Path


def configure() -> None:
    spec = importlib.util.find_spec("PySide6")
    if spec is None or not spec.submodule_search_locations:
        return
    qt = Path(spec.submodule_search_locations[0]) / "Qt"
    defaults = {
        "QT_PLUGIN_PATH": qt / "plugins",
        "QT_QPA_PLATFORM_PLUGIN_PATH": qt / "plugins" / "platforms",
        "QTWEBENGINEPROCESS_PATH": qt / "libexec" / "QtWebEngineProcess",
        "QTWEBENGINE_RESOURCES_PATH": qt / "resources",
        "QTWEBENGINE_LOCALES_PATH": qt / "translations" / "qtwebengine_locales",
    }
    for key, value in defaults.items():
        os.environ[key] = str(value)  # always override: conda's qt.conf values are wrong for PySide6
    if os.environ.get("WAYLAND_DISPLAY") and "QT_QPA_PLATFORM" not in os.environ:
        os.environ["QT_QPA_PLATFORM"] = "wayland"
    # Chromium has no GPU in WSL; software rendering is fine for text and quiet this way.
    os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu")
