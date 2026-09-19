"""Keep the web view offline: block every network request; web links open in the user's own browser;
internal 'lumen:' links are handed to the app."""
from __future__ import annotations

import shutil
import subprocess

from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineUrlRequestInterceptor

REMOTE_SCHEMES = {"http", "https", "ws", "wss", "ftp"}


def open_external(url: str) -> bool:
    """Open a web link in the default browser. On WSL, hand it to Windows (wslview or explorer.exe)."""
    for cmd in ("wslview", "explorer.exe"):
        exe = shutil.which(cmd)
        if exe:
            subprocess.Popen([exe, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    return QDesktopServices.openUrl(QUrl(url))


class BlockRemote(QWebEngineUrlRequestInterceptor):
    """Any request to a remote URL (images, scripts, fonts, pages) is blocked."""

    def interceptRequest(self, info) -> None:  # noqa: N802 (Qt API name)
        if info.requestUrl().scheme().lower() in REMOTE_SCHEMES:
            info.block(True)


class LocalPage(QWebEnginePage):
    """Remote links open outside the app; 'lumen:...' links are emitted as internalLink."""

    internalLink = Signal(QUrl)

    def acceptNavigationRequest(self, url: QUrl, nav_type, is_main_frame: bool) -> bool:  # noqa: N802
        scheme = url.scheme().lower()
        clicked = nav_type == QWebEnginePage.NavigationType.NavigationTypeLinkClicked
        if scheme in REMOTE_SCHEMES:
            if clicked:
                open_external(url.toString())
            return False
        if scheme == "lumen":
            if clicked:
                self.internalLink.emit(url)
            return False
        return super().acceptNavigationRequest(url, nav_type, is_main_frame)
