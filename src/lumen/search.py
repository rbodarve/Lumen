"""Offline full-text search (SQLite FTS5) in data/search.db. No Qt here (testable).

Two parts: 'course' (lessons, quiz questions, cards, exercises; rebuilt only when they change) and 'sources'
(the converted text of your library in sources/text; rebuilt only when sources/index.yaml changes).
Notes are searched straight from lumen.db so they're always current.
"""
from __future__ import annotations

import hashlib
import inspect
import re
from pathlib import Path

import yaml

from lumen import paths
from lumen.content import Course
from lumen.db import connect

CHUNK_WORDS = 400  # source texts are split into passages so results point near the right place


def plain_text(md: str) -> str:
    """Strip Markdown so result snippets read as prose.

    Matching is unaffected (FTS5 splits on punctuation either way); this is purely so a snippet reads
    "the weights computed from the content itself" instead of "**weights** | $\\alpha$ | ## Heading".
    """
    t = re.sub(r"```[a-zA-Z]*\n(.*?)```", r"\1", md, flags=re.S)   # keep the code, drop the fences
    link = re.compile(r"!?\[([^\[\]]*)\]\([^)]*\)")
    while link.search(t):                                          # links and images -> their text; repeat for a
        t = link.sub(r"\1", t)                                   # badge link wrapping an image: [![x](img)](url)
    t = re.sub(r"^\s{0,3}#{1,6}\s*", "", t, flags=re.M)            # headings
    t = re.sub(r"^\s*[-*+]\s+", "", t, flags=re.M)                 # bullet markers
    t = re.sub(r"^\s*\|?[-: |]{6,}\|?\s*$", " ", t, flags=re.M)    # table rules and horizontal rules
    t = t.replace("|", " ")                                        # table cell separators
    t = re.sub(r"[*_`]{1,3}", "", t)                               # emphasis and inline code
    t = t.replace("$", "")                                         # math delimiters, keeping the maths
    return re.sub(r"[ \t]+", " ", t).strip()


class SearchIndex:
    def __init__(self, path: Path | str):
        self.conn = connect(path)
        self.conn.executescript(
            "CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(kind UNINDEXED, ref UNINDEXED, loc UNINDEXED, title, body,"
            " tokenize='porter unicode61');"
            "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);")

    def close(self) -> None:
        self.conn.close()

    def _meta(self, key: str) -> str | None:
        r = self.conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return r[0] if r else None

    def index_course(self, course: Course, force: bool = False) -> None:
        """(Re)index the lessons, quizzes, cards and exercises; skipped when neither they nor the indexing code changed."""
        stamp = hashlib.sha256(repr([(l.id, l.title, l.body, [(q.prompt, q.choices, q.explain) for q in l.questions],
                                      [(c.front, c.back) for c in l.cards], [(x.title, x.prompt, x.hints) for x in l.exercises])
                                     for l in course.lessons]).encode()
                               + (inspect.getsource(plain_text) + inspect.getsource(SearchIndex.index_course)).encode()).hexdigest()
        if not force and self._meta("course_stamp") == stamp:
            return
        with self.conn:
            self.conn.execute("DELETE FROM docs WHERE kind IN ('lesson', 'question', 'card', 'exercise')")
            self.conn.execute("INSERT OR REPLACE INTO meta VALUES ('course_stamp', ?)", (stamp,))
            for l in course.lessons:
                body = plain_text(l.body)
                if body.startswith(l.title):  # the body opens with the title as an H1; don't say it twice
                    body = body[len(l.title):].lstrip()
                self.conn.execute("INSERT INTO docs VALUES ('lesson', ?, '', ?, ?)", (l.id, l.title, body))
                for q in l.questions:
                    self.conn.execute("INSERT INTO docs VALUES ('question', ?, '', ?, ?)",
                                      (l.id, l.title, plain_text(q.prompt + "\n" + " ".join(q.choices) + "\n" + q.explain)))
                for c in l.cards:
                    self.conn.execute("INSERT INTO docs VALUES ('card', ?, '', ?, ?)",
                                      (l.id, l.title, plain_text(c.front + "\n" + c.back)))
                for x in l.exercises:
                    self.conn.execute("INSERT INTO docs VALUES ('exercise', ?, '', ?, ?)",
                                      (l.id, l.title, plain_text(x.title + "\n" + x.prompt + "\n" + "\n".join(x.hints))))

    def index_sources(self, course: Course, force: bool = False) -> int:
        """(Re)index sources/text if sources/index.yaml changed. Returns passages indexed (0 = up to date)."""
        idx_file = paths.SOURCES / "index.yaml"
        if not idx_file.exists():
            return 0
        stamp = str(idx_file.stat().st_mtime_ns) + hashlib.sha256((inspect.getsource(plain_text) + inspect.getsource(SearchIndex._flush)).encode()).hexdigest()[:12]  # code change -> rebuild
        if not force and self._meta("sources_stamp") == stamp:
            return 0
        index = yaml.safe_load(idx_file.read_text(encoding="utf-8")) or {}
        n = 0
        with self.conn:
            self.conn.execute("DELETE FROM docs WHERE kind='source'")
            for rid, info in index.items():
                f = paths.ROOT / info["text"]
                if not f.exists() or rid not in course.resources:  # sources of other curricula stay out
                    continue
                title = course.resources[rid].get("title", rid)
                loc, buf, words = "", [], 0
                for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                    m = re.match(r"^=== (PAGE \d+|FILE .+) ===$", line)
                    if m:
                        n += self._flush(rid, loc, title, buf)
                        loc, buf, words = m.group(1), [], 0
                        continue
                    buf.append(line)
                    words += len(line.split())
                    if words >= CHUNK_WORDS:
                        n += self._flush(rid, loc, title, buf)
                        buf, words = [], 0
                n += self._flush(rid, loc, title, buf)
            self.conn.execute("INSERT OR REPLACE INTO meta VALUES ('sources_stamp', ?)", (stamp,))
        return n

    def _flush(self, rid: str, loc: str, title: str, buf: list[str]) -> int:
        text = "\n".join(buf).strip()
        if len(text.split()) < 5:
            return 0
        self.conn.execute("INSERT INTO docs VALUES ('source', ?, ?, ?, ?)", (rid, loc, title, plain_text(text)))
        return 1

    def search(self, query: str, limit: int = 60) -> list[dict]:
        q = to_fts_query(query)
        if not q:
            return []
        rows = self.conn.execute(
            "SELECT kind, ref, loc, title, snippet(docs, 4, char(2), char(3), ' … ', 18) FROM docs WHERE docs MATCH ? "
            "ORDER BY CASE kind WHEN 'lesson' THEN 0 WHEN 'exercise' THEN 1 WHEN 'card' THEN 2 WHEN 'question' THEN 3 ELSE 4 END,"
            " rank LIMIT ?",
            (q, limit)).fetchall()
        return [{"kind": k, "ref": r, "loc": loc, "title": t, "snippet": s} for k, r, loc, t, s in rows]


def to_fts_query(text: str) -> str:
    """Turn free text into a safe FTS5 query: words ANDed, "quoted phrases" kept, last word prefix-matched."""
    phrases = re.findall(r'"([^"]+)"', text)
    rest = re.sub(r'"[^"]*"', " ", text)
    words = re.findall(r"[\w]+", rest, flags=re.UNICODE)
    parts = ['"' + p.replace('"', "") + '"' for p in phrases if p.strip()]
    parts += [f'"{w}"' for w in words[:-1]]
    if words:
        parts.append(f'"{words[-1]}"*')
    return " ".join(parts)
