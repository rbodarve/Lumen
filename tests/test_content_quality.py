"""Quality gates for written content (run on every commit).

- Every auto-checked exercise: the solution shown in the lesson passes that exercise's own checks,
  and the untouched starter code does NOT (otherwise the checks prove nothing).
- Every lesson has a quiz, flashcards and exercises; ids are well formed; sources exist.

A passing exercise is remembered in .pytest_cache/lumen-exercise-ok.json (git-ignored), keyed by a hash of its solution, starter, checks,
the checker code that runs it and the versions of Python and the libraries in LIBS, so only new or changed exercises are re-run.
"""
import ast
import hashlib
import inspect
import json
import re
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

from lumen import checker, paths
from lumen.content import list_curricula, load_course
from lumen.render import markdown_to_html

COURSES = [load_course(paths.content_dir(cid)) for cid in list_curricula()]
LESSONS = [l for c in COURSES for l in c.lessons]
AUTO = [(l, x) for l in LESSONS for x in l.exercises if x.auto_checked]
CODE = re.compile(r"```python\n(.*?)```", re.S)
CHECKER_SRC = checker._RUNNER + inspect.getsource(checker.run_checks)  # the code that decides pass or fail
LIBS = [f"{p} {version(p)}" for p in  # every library the exercises import
        ("numpy", "scikit-learn", "torch", "pandas", "pydantic", "matplotlib", "scipy", "statsmodels", "joblib")]
OK_FILE = Path(__file__).resolve().parents[1] / ".pytest_cache" / "lumen-exercise-ok.json"
OK = set(json.loads(OK_FILE.read_text())) if OK_FILE.exists() else set()


@pytest.mark.parametrize("course", COURSES, ids=lambda c: c.content_dir.name)
def test_content_loads_without_problems(course):
    assert course.problems == []


@pytest.mark.parametrize("lesson,ex", AUTO, ids=[f"{l.id}:{x.id}" for l, x in AUTO])
def test_solution_passes_and_starter_fails(lesson, ex, tmp_path):
    blocks = CODE.findall(ex.solution)
    assert blocks, "an auto-checked exercise needs a ```python solution block"
    digest = hashlib.sha256(json.dumps([blocks, ex.starter, ex.checks, CHECKER_SRC, sys.version, LIBS]).encode()).hexdigest()
    if digest in OK:
        return
    f = tmp_path / "solution.py"
    f.write_text("\n\n".join(blocks), encoding="utf-8")
    run = checker.run_checks(f, ex.checks)
    assert run["error"] is None, run["error"]
    assert run["passed"] == run["total"], [r for r in run["results"] if not r["ok"]]
    f.write_text(ex.starter or "\n", encoding="utf-8")
    starter_run = checker.run_checks(f, ex.checks)
    assert starter_run["passed"] < starter_run["total"], "the starter code already passes every check"
    OK.add(digest)
    OK_FILE.parent.mkdir(exist_ok=True)
    OK_FILE.write_text(json.dumps(sorted(OK)))


NETWORK = ("socket", "ssl", "urllib.request", "http", "ftplib", "smtplib", "xmlrpc", "imaplib", "poplib", "asyncio",
           "webbrowser", "subprocess", "torch.hub", "sklearn.datasets.fetch_")  # name prefixes
IMPORTABLE = set(sys.stdlib_module_names) | {p.split()[0].replace("scikit-learn", "sklearn") for p in LIBS} | {"student"}


@pytest.mark.parametrize("lesson,ex", AUTO, ids=[f"{l.id}:{x.id}" for l, x in AUTO])
def test_exercise_code_imports_only_offline_libraries(lesson, ex):
    """Checks run offline: no network modules, no package outside LIBS (whose versions key the cache above)."""
    for code in [*CODE.findall(ex.solution), ex.starter or "", *(c["code"] for c in ex.checks)]:
        try:
            tree = ast.parse(code)
        except SyntaxError:  # a starter may be deliberately broken
            continue
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                [f"{node.module}.{a.name}" for a in node.names] if isinstance(node, ast.ImportFrom) and node.module else []
            assert {n.split(".")[0] for n in names} <= IMPORTABLE, names
            assert not any(n.startswith(NETWORK) for n in names), names


@pytest.mark.parametrize("lesson", [l for l in LESSONS if l.id != "w01-00-welcome"],
                         ids=lambda l: f"{l.path.parent.parent.name}:{l.id}")
def test_every_lesson_is_complete(lesson):
    assert re.fullmatch(r"w\d{2}-\d{2}-[a-z0-9-]+", lesson.id)
    assert lesson.minutes > 0 and lesson.objectives and lesson.sources
    assert len(lesson.questions) >= 4, "at least 4 quiz questions"
    assert len(lesson.cards) >= 4, "at least 4 flashcards"
    assert len(lesson.exercises) >= 2, "at least 2 exercises"
    if "```python" in lesson.body:  # the checker runs Python only; Java/networking lessons use self-checked exercises
        assert any(x.auto_checked for x in lesson.exercises), "at least one auto-checked exercise"


def _texts(lesson):
    """Every Markdown text of a lesson, with a label for the failure message."""
    yield "lesson", lesson.body
    for x in lesson.exercises:
        yield from ((f"{x.id} prompt", x.prompt), (f"{x.id} solution", x.solution), *((f"{x.id} hint", h) for h in x.hints))
    for q in lesson.questions:
        yield from ((f"{q.id} prompt", q.prompt), (f"{q.id} explain", q.explain))
    for c in lesson.cards:
        yield from (("card", c.front), ("card", c.back))


RENDERED = re.compile(r"<pre.*?</pre>|<code.*?</code>|<(div|span) class=\"math.*?</\1>", re.S)  # code and math that did render


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda l: l.id)
def test_no_raw_markup_is_shown(lesson):
    """Lists, code fences, bold and math must render, not show up as typed."""
    for where, text in _texts(lesson):
        rest = RENDERED.sub("", markdown_to_html(text or ""))
        for p in re.findall(r"<p>(.*?)</p>", rest, re.S):
            assert not re.search(r"\n\s*[-*] |\n\s*\d+\. .*\n\s*\d+\. ", p), f"{where}: a list runs into the paragraph: {p[:80]}"
        raw = re.search(r".{0,30}(\*\*|```|\$[A-Za-z\\{]).{0,30}", re.sub("<[^>]+>", "", rest))
        assert not raw, f"{where}: {raw.group(0)}"
    # these are shown as plain text: no math there
    plain = lesson.objectives + [c for q in lesson.questions for c in q.choices or []]
    assert not [t for t in plain if re.search(r"\$[^$]*[\\^_][^$]*\$|\$\w+\$", t)]
