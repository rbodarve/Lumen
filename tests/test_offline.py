"""The web view must stay offline: every remote request is blocked (lumen.offline.BlockRemote)."""
import pytest

from qt_helpers import wait_for


class FakeInfo:
    """Stands in for QWebEngineUrlRequestInfo: a URL, and a record of block()."""

    def __init__(self, url):
        from PySide6.QtCore import QUrl
        self.url, self.blocked = QUrl(url), False

    def requestUrl(self):  # noqa: N802 (Qt API name)
        return self.url

    def block(self, on):
        self.blocked = on


@pytest.mark.parametrize("url,blocked", [
    ("http://192.0.2.1/x.png", True), ("https://192.0.2.1/x.js", True), ("HTTPS://192.0.2.1/", True),
    ("ws://192.0.2.1/", True), ("wss://192.0.2.1/", True), ("ftp://192.0.2.1/f", True),
    ("file:///C:/lumen/assets/lumen.css", False), ("data:text/plain,hi", False), ("lumen:lesson?id=x", False),
])
def test_block_remote_decides_by_scheme(app, url, blocked):
    from lumen.offline import BlockRemote
    info = FakeInfo(url)
    BlockRemote().interceptRequest(info)
    assert info.blocked is blocked


REMOTE_IMG = ("<html><body><img src='http://192.0.2.1/remote.png' "
              "onerror=\"document.title='img-failed'\" onload=\"document.title='img-loaded'\"></body></html>")
# 192.0.2.1 is a documentation-only address (RFC 5737): nothing real is contacted even if blocking broke.


_keep = []  # Qt objects that must outlive the test (a profile must outlive its pages)


def _title_after_load(view):
    from lumen.ui.common import show_html
    show_html(view, REMOTE_IMG)
    assert wait_for(lambda: view.title() in ("img-failed", "img-loaded"), ms=10000), view.title()
    return view.title()


def test_app_web_view_cannot_load_a_remote_image(app):
    """The app's own web view: the blocker is installed, and a remote image fails."""
    from lumen.offline import BlockRemote
    from lumen.ui import common
    view = common.web_view()
    assert isinstance(common._blocker, BlockRemote)
    assert _title_after_load(view) == "img-failed"


def test_blocker_stops_a_remote_request_that_gets_past_qt(app):
    """Qt already refuses remote URLs from local pages. Switch that guard off on a private profile:
    the request must then reach BlockRemote and be blocked (the second line of defence)."""
    from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from lumen.offline import BlockRemote, LocalPage

    class Spy(BlockRemote):
        seen = []

        def interceptRequest(self, info):  # noqa: N802 (Qt API name)
            self.seen.append(info.requestUrl().toString())
            super().interceptRequest(info)

    profile, spy = QWebEngineProfile(), Spy()
    profile.setUrlRequestInterceptor(spy)
    view = QWebEngineView()
    view.setPage(LocalPage(profile, view))
    view.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
    _keep.extend([profile, spy, view])
    assert _title_after_load(view) == "img-failed"
    assert "http://192.0.2.1/remote.png" in Spy.seen
