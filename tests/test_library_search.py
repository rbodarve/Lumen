import json
import sqlite3
from pathlib import Path

import pytest

from lumen import library, paths, views
from lumen.content import load_course
from lumen.db import Database
from lumen.search import SearchIndex, to_fts_query


def test_open_kind_and_root_guard(tmp_path: Path):
    (tmp_path / "a.pdf").write_bytes(b"%PDF")
    (tmp_path / "b.mdx").write_text("x")
    (tmp_path / "c.ipynb").write_text("{}")
    assert library.open_kind(tmp_path / "a.pdf") == "pdf"
    assert library.open_kind(tmp_path / "b.mdx") == "markdown"
    assert library.open_kind(tmp_path / "c.ipynb") == "notebook"
    assert library.open_kind(tmp_path) == "folder"
    assert not library.inside_root(Path("/etc/passwd"))
    assert library.inside_root(paths.ROOT / "content" / "resources.yaml")


def test_notebook_and_mdx_conversion(tmp_path: Path):
    nb = {"cells": [{"cell_type": "markdown", "source": ["# Title"]}, {"cell_type": "code", "source": ["x = 1"]}]}
    f = tmp_path / "n.ipynb"
    f.write_text(json.dumps(nb))
    md = library.notebook_markdown(f)
    assert "# Title" in md and "```python\nx = 1\n```" in md
    assert library.mdx_to_markdown("import X from 'y'\n<Card title='a'>Hello</Card>").strip() == "Hello"


def test_transcript_lookup_for_a_series():
    course = load_course(paths.CONTENT)
    files = library.transcript_files(course.resources["yt-3b1b-essence-linear-algebra"])
    if not files:
        pytest.skip("transcripts are git-ignored: only present on the study machine")
    assert files[0].name.startswith("3b1b-linalg-")


def test_fts_query_is_safe():
    assert to_fts_query('gradient "chain rule" desc') == '"chain rule" "gradient" "desc"*'
    assert to_fts_query("") == ""
    assert to_fts_query("a'b; DROP") == '"a" "b" "DROP"*'


def test_course_search(tmp_path: Path):
    course = load_course(paths.CONTENT)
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


def test_resource_and_library_pages():
    course = load_course(paths.CONTENT)
    page = views.resource_page(course, "think-python-3e")
    assert "Think Python" in page and "lumen:open?id=think-python-3e" in page
    online = views.resource_page(course, "web-khan-calculus")
    assert "online only" in online and "lumen:open" not in online
    lib = views.library_page(course)
    assert "Week 1" in lib and "lumen:resource?id=" in lib
    assert "lumen:resource?id=think-python-3e" in views.lesson_page(course, course.lesson("w01-00-welcome"), False, False)
