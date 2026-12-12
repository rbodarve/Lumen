"""Shared UI helpers."""
from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView

from lumen import paths, settings
from lumen.offline import BlockRemote, LocalPage

_blocker: BlockRemote | None = None


def web_view(parent=None) -> QWebEngineView:
    """A web view that can only show local content (remote requests are blocked)."""
    global _blocker
    profile = QWebEngineProfile.defaultProfile()
    if _blocker is None:
        _blocker = BlockRemote()  # module-level reference: Qt doesn't take ownership
        profile.setUrlRequestInterceptor(_blocker)
    view = QWebEngineView(parent)
    view.setPage(LocalPage(profile, view))
    return view


def show_html(view: QWebEngineView, html: str) -> None:
    # base URL = assets folder, so katex/ and lumen.css resolve locally
    s = settings.load()
    view.setZoomFactor(s["text_size"] / 100)
    view.setHtml(settings.themed(html, s["theme"]), QUrl.fromLocalFile(str(paths.ASSETS) + "/"))


def fit_view_height(view: QWebEngineView, container_height: int, minimum: int = 200, maximum: int = 340,
                     fraction: float = 0.32) -> None:
    """Bound a web view to a share of its container's height (a question or card is a line or two of text;
    letting the view expand would strand the controls below it far from what they act on)."""
    view.setFixedHeight(max(minimum, min(int(container_height * fraction), maximum)))
