"""Shared UI helpers."""
from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView

from lumen import paths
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
    view.setHtml(html, QUrl.fromLocalFile(str(paths.ASSETS) + "/"))
