"""Colour themes for the whole app: Qt widgets, the curriculum picker and the lesson pages.

"system" (Follow Windows) keeps Qt's own style and lets lesson pages follow Windows through CSS
prefers-color-scheme. Every other theme sets the Fusion style with its palette and injects its colours
into each page as CSS variables (the names lumen.css uses)."""
from __future__ import annotations

# label, dark?, page/widget colours, picker gradient (3 stops; the picker's text is white, so keep them dark)
THEMES = {
    "metallic": ("Metallic", False,
                 {"window": "#d5dae0", "base": "#f3f5f7", "text": "#1b2026", "muted": "#56606b", "line": "#b3bcc6",
                  "accent": "#3f6584", "soft": "#e3e7eb"},
                 ("#23282f", "#59636e", "#1b1f25")),
    "earth": ("Earth", False,
              {"window": "#e4d8c3", "base": "#fbf6ec", "text": "#2f2418", "muted": "#6b5a45", "line": "#cdb999",
               "accent": "#8a5a2b", "soft": "#f1e8d6"},
              ("#2e2114", "#6b4f2e", "#22180e")),
    "space": ("Space", True,
              {"window": "#11132a", "base": "#0a0b1a", "text": "#e4e6ff", "muted": "#9a9cc6", "line": "#2c2f5a",
               "accent": "#8c7bff", "soft": "#161937"},
              ("#05060f", "#1d2052", "#0a0b1d")),
    "ocean": ("Ocean", False,
              {"window": "#cfe3e8", "base": "#f2f9fa", "text": "#0f2a33", "muted": "#4a6a74", "line": "#a6c7cf",
               "accent": "#0b6f86", "soft": "#e0eff2"},
              ("#032b3a", "#0b5e73", "#021c26")),
    "forest": ("Forest", True,
               {"window": "#17251c", "base": "#101a13", "text": "#e1ecdf", "muted": "#9db59f", "line": "#2f4535",
                "accent": "#7fbf6a", "soft": "#18261b"},
               ("#0f2a1a", "#2f5a3a", "#0a1f12")),
    "light": ("Light", False,
              {"window": "#eef0f2", "base": "#ffffff", "text": "#1f2328", "muted": "#59636e", "line": "#d1d9e0",
               "accent": "#0b6bcb", "soft": "#f6f8fa"},
              ("#0b2a4a", "#134a7c", "#0a1f36")),
    "dark": ("Dark", True,
             {"window": "#161b22", "base": "#0d1117", "text": "#e6edf3", "muted": "#9198a1", "line": "#3d444d",
              "accent": "#4493f8", "soft": "#161b22"},
             ("#0d1117", "#1f2937", "#090c10")),
}
SYSTEM_GRADIENT = ("#0b2a4a", "#134a7c", "#0a1f36")  # the picker's original look
CHOICES = ("metallic", "system", *[k for k in THEMES if k != "metallic"])
LABELS = {"system": "Follow Windows", **{k: v[0] for k, v in THEMES.items()}}

_qt_default: tuple | None = None  # Qt's own style name and palette, to restore for "system"


def page_css(theme: str) -> str:
    """CSS that sets lumen.css's colour variables for a theme ("" for system)."""
    if theme not in THEMES:
        return ""
    _, dark, c, _ = THEMES[theme]
    css = (f":root {{ --fg: {c['text']}; --muted: {c['muted']}; --line: {c['line']}; --bg: {c['base']}; "
           f"--accent: {c['accent']}; --soft: {c['soft']}; }}")
    if dark:  # Pygments colours assume a light background: keep code blocks a light card
        css += " .highlight { background: #f6f8fa; } .highlight, .highlight pre, .highlight code { color: #1f2328; }"
    return css


def gradient(theme: str) -> tuple[str, str, str]:
    return THEMES[theme][3] if theme in THEMES else SYSTEM_GRADIENT


def apply_qt(app, theme: str) -> None:
    """Style every Qt widget for the theme; "system" restores Qt's own style and palette."""
    from PySide6.QtGui import QColor, QPalette
    global _qt_default
    if _qt_default is None:
        _qt_default = (app.style().name(), app.palette())
    if theme not in THEMES:
        app.setStyle(_qt_default[0])
        app.setPalette(_qt_default[1])
        return
    c = THEMES[theme][2]
    p = QPalette()
    R = QPalette.ColorRole
    for role, key in ((R.Window, "window"), (R.WindowText, "text"), (R.Base, "base"), (R.AlternateBase, "soft"),
                      (R.Text, "text"), (R.Button, "window"), (R.ButtonText, "text"), (R.Highlight, "accent"),
                      (R.ToolTipBase, "base"), (R.ToolTipText, "text"), (R.PlaceholderText, "muted"),
                      (R.Link, "accent"), (R.Mid, "line"), (R.Midlight, "soft")):
        p.setColor(role, QColor(c[key]))
    p.setColor(R.HighlightedText, QColor("#ffffff"))
    p.setColor(QPalette.ColorGroup.Disabled, R.Text, QColor(c["muted"]))
    p.setColor(QPalette.ColorGroup.Disabled, R.ButtonText, QColor(c["muted"]))
    app.setStyle("Fusion")
    app.setPalette(p)
