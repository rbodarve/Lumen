"""Keep the web view offline: block every network request; open clicked web links in the system browser."""
from __future__ import annotations

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineUrlRequestInterceptor

REMOTE_SCHEMES = {"http", "https", "ws", "wss", "ftp"}


class BlockRemote(QWebEngineUrlRequestInterceptor):
    """Any request to a remote URL (images, scripts, fonts, pages) is blocked."""

    def interceptRequest(self, info) -> None:  # noqa: N802 (Qt API name)
        if info.requestUrl().scheme().lower() in REMOTE_SCHEMES:
            info.block(True)


class LocalPage(QWebEnginePage):
    """Clicking a web link opens it in the user's own browser instead of loading it in the app."""

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:  # noqa: N802
        if url.scheme().lower() in REMOTE_SCHEMES:
            if nav_type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked:
                QDesktopServices.openUrl(url)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)
