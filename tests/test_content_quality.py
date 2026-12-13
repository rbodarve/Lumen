"""Quality gates for written content (run on every commit).

- Every auto-checked exercise: the solution shown in the lesson passes that exercise's own checks,
  and the untouched starter code does NOT (otherwise the checks prove nothing).
- Every lesson has a quiz, flashcards and exercises; ids are well formed; sources exist.

A passing exercise is remembered in .pytest_cache/lumen-exercise-ok.json (git-ignored), keyed by a hash of its solution, starter, checks,
the checker code that runs it and the versions of Python and the libraries in LIBS, so only new or changed exercises are re-run.
"""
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

COURSES = [load_course(paths.content_dir(cid)) for cid in list_curricula()]
LESSONS = [l for c in COURSES for l in c.lessons]
AUTO = [(l, x) for l in LESSONS for x in l.exercises if x.auto_checked]
CODE = re.compile(r"```python\n(.*?)```", re.S)
CHECKER_SRC = checker._RUNNER + inspect.getsource(checker.run_checks)  # the code that decides pass or fail
LIBS = [f"{p} {version(p)}" for p in  # every library the exercises import
        ("numpy", "scikit-learn", "torch", "pandas", "pydantic", "matplotlib", "scipy", "statsmodels")]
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
