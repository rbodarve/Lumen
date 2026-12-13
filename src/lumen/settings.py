"""App-wide settings (all curricula), kept in data/settings.json. Per-curriculum pace stays in each database."""
from __future__ import annotations

import json
from datetime import datetime

from lumen import paths, themes

FILE = paths.ROOT / "data" / "settings.json"
DEFAULTS = {"theme": "metallic", "text_size": 100, "exercise_timeout": 20, "clock": "24"}
CHOICES = {"theme": themes.CHOICES, "clock": ("24", "12")}
RANGES = {"text_size": (80, 150), "exercise_timeout": (10, 120)}


def _valid(key: str, value) -> bool:
    if key in CHOICES:
        return value in CHOICES[key]
    lo, hi = RANGES[key]
    return isinstance(value, int) and lo <= value <= hi


def load() -> dict:
    """The saved settings; a missing file, an unknown key or a bad value falls back to the default."""
    try:
        saved = json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    return {k: saved[k] if k in saved and _valid(k, saved[k]) else d for k, d in DEFAULTS.items()}


def save(values: dict) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(json.dumps(values, indent=2), encoding="utf-8")


def themed(page_html: str, theme: str) -> str:
    """Give the page the theme's colours; "system" leaves it to the Windows setting (CSS prefers-color-scheme)."""
    css = themes.page_css(theme)
    return page_html.replace("</head>", f"<style>{css}</style></head>", 1) if css else page_html


def clock_text(now: datetime, clock: str) -> str:
    return now.strftime("%H:%M") if clock == "24" else now.strftime("%I:%M %p").lstrip("0")
