import json
import sqlite3
from pathlib import Path

import pytest

from lumen import library, paths, views
from lumen.db import Database
from lumen.search import SearchIndex, plain_text, to_fts_query


def test_open_kind_and_root_guard(tmp_path: Path):
    (tmp_path / "a.pdf").write_bytes(b"%PDF")
    (tmp_path / "b.mdx").write_text("x")
    (tmp_path / "c.ipynb").write_text("{}")
    assert library.open_kind(tmp_path / "a.pdf") == "pdf"
    assert library.open_kind(tmp_path / "b.mdx") == "markdown"
    assert library.open_kind(tmp_path / "c.ipynb") == "notebook"
    assert library.open_kind(tmp_path) == "folder"
    assert not library.inside_root(Path("/etc/passwd"))
    assert library.inside_root(paths.CONTENT / "resources.yaml")


def test_notebook_and_mdx_conversion(tmp_path: Path):
    nb = {"cells": [{"cell_type": "markdown", "source": ["# Title"]}, {"cell_type": "code", "source": ["x = 1"]}]}
    f = tmp_path / "n.ipynb"
    f.write_text(json.dumps(nb))
    md = library.notebook_markdown(f)
    assert "# Title" in md and "```python\nx = 1\n```" in md
    assert library.mdx_to_markdown("import X from 'y'\n<Card title='a'>Hello</Card>").strip() == "Hello"


def test_transcript_lookup_for_a_series(course):
    files = library.transcript_files(course.resources["yt-3b1b-essence-linear-algebra"])
    if not files:
        pytest.skip("transcripts are git-ignored: only present on the study machine")
    assert files[0].name.startswith("3b1b-linalg-")


def test_fts_query_is_safe():
    assert to_fts_query('gradient "chain rule" desc') == '"chain rule" "gradient" "desc"*'
    assert to_fts_query("") == ""
    assert to_fts_query("a'b; DROP") == '"a" "b" "DROP"*'


def test_course_search(course, tmp_path: Path):
    idx = SearchIndex(tmp_path / "s.db")
    idx.index_course(course)
    hits = idx.search("variable")
    assert any(h["kind"] == "lesson" and h["ref"] == "w01-00-welcome" for h in hits)
    assert any(h["kind"] == "card" for h in hits)
    assert "\x02" in hits[0]["snippet"]  # highlight markers are control characters, not [[ ]]


def test_notes_bookmarks_backup(tmp_path: Path):
    db = Database(tmp_path / "l.db")
    db.set_note("L1", "first")
    db.set_note("L1", "second")  # one note per lesson: updated, not duplicated
    assert db.get_note("L1") == "second" and len(db.all_notes()) == 1
    assert [n["lesson_id"] for n in db.search_notes(["seco"])] == ["L1"]
    db.set_note("L1", "  ")  # empty note deletes it
    assert db.get_note("L1") == ""
    assert db.toggle_bookmark("L1") is True and db.bookmarked_ids() == ["L1"]
    assert db.toggle_bookmark("L1") is False and db.bookmarked_ids() == []
    rid = db.add_error_report("L1", "typo")
    db.resolve_error_report(rid)
    assert db.open_error_reports() == []
    db.set_note("L2", "keep me")
    db.backup_to(tmp_path / "b" / "copy.db")
    assert sqlite3.connect(tmp_path / "b" / "copy.db").execute("SELECT body FROM notes").fetchone()[0] == "keep me"


def test_resource_and_library_pages(course):
    page = views.resource_page(course, "think-python-3e")
    assert "Think Python" in page and "lumen:open?id=think-python-3e" in page
    online = views.resource_page(course, "web-khan-calculus")
    assert "online only" in online and "lumen:open" not in online
    lib = views.library_page(course)
    assert "Week 1" in lib and "lumen:resource?id=" in lib
    assert "lumen:resource?id=think-python-3e" in views.lesson_page(course, course.lesson("w01-00-welcome"), False, False)


def test_plain_text_strips_markdown_for_snippets():
    md = ("## The problem it solves\n"
          "Attention takes a **weighted average**, with `weights` from the content.\n"
          "| $T$ | Resulting distribution |\n|---|---|\n| 0.7 | balanced |\n"
          "- a bullet\n"
          "See [the post](https://example.com/x).\n")
    out = plain_text(md)
    for noise in ("##", "**", "`", "|---|", "$", "](http"):
        assert noise not in out, f"{noise!r} survived: {out!r}"
    # the words themselves must remain, or search would stop matching them
    for word in ("problem", "weighted", "average", "weights", "balanced", "bullet", "the post"):
        assert word in out, f"{word!r} was lost: {out!r}"


def test_lesson_snippets_have_no_markdown(course, tmp_path):
    si = SearchIndex(tmp_path / "s.db")
    si.index_course(course)
    hits = [h for h in si.search("attention") if h["kind"] == "lesson"]
    assert hits, "expected lesson hits for 'attention'"
    for h in hits[:8]:
        text = h["snippet"].replace("\x02", "").replace("\x03", "")
        assert "**" not in text and "##" not in text, f"markdown in snippet: {text!r}"
    si.close()


def test_exercises_are_searchable(course, tmp_path):
    from lumen.search import SearchIndex
    idx = SearchIndex(tmp_path / "s.db")
    idx.index_course(course)
    assert any(h["kind"] == "exercise" for h in idx.search("greeting"))


def test_course_index_rebuild_restores_lost_rows(win, monkeypatch):
    """Study > Rebuild search index repairs the course rows too, although the course itself hasn't changed."""
    monkeypatch.setattr(win.search, "index_sources", lambda course, force=False: 0)  # the library part is slow and not under test
    with win.search.conn:
        win.search.conn.execute("DELETE FROM docs WHERE kind='lesson'")
    win._ensure_source_index(force=True)
    assert any(h["kind"] == "lesson" for h in win.search.search("variable"))
