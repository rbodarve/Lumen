"""Auto-checked coding exercises, offline and with no AI. No Qt here (testable).

An exercise may define `starter` code and `checks`. The learner's file lives in work/week-NN/<lesson>__<id>.py
(git-ignored: it's personal work). Checks run in a separate Python process (the same datasci interpreter)
with a time limit. Each check is Python code that can use:
    student  - the learner's module (their functions and variables)
    output   - everything the learner's file printed when it ran
and fails by raising (usually AssertionError with a helpful message).
Only the learner's own code on their own machine is run.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from lumen import paths, settings

TIMEOUT_S = settings.DEFAULTS["exercise_timeout"]  # PyTorch alone can take 3-5 s to import cold

_MARKER = "@@lumen-result@@"  # the runner prints this right before its JSON line
_RUNNER = r"""
import contextlib, importlib.util, io, json, sys, traceback
spec = json.load(sys.stdin)
out, results, error, student = io.StringIO(), [], None, None
try:
    with contextlib.redirect_stdout(out):
        s = importlib.util.spec_from_file_location("student", spec["path"])
        student = importlib.util.module_from_spec(s)
        s.loader.exec_module(student)
except BaseException:
    error = traceback.format_exc(limit=4)
output = out.getvalue()
for c in spec["checks"]:
    if error:
        results.append({"name": c["name"], "ok": False, "msg": "your file raised an error before the checks could run"})
        continue
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(c["code"], {"student": student, "output": output})
        results.append({"name": c["name"], "ok": True, "msg": ""})
    except AssertionError as e:
        results.append({"name": c["name"], "ok": False, "msg": str(e) or "check failed"})
    except BaseException as e:
        results.append({"name": c["name"], "ok": False, "msg": f"{type(e).__name__}: {e}"})
print("\n" + spec["marker"] + json.dumps({"results": results, "error": error, "output": output[-2000:]}), flush=True)
"""


def work_file(lesson_id: str, week: int, exercise_id: str, root: Path | None = None) -> Path:
    return (root or paths.ROOT) / "work" / f"week-{week:02d}" / f"{lesson_id}__{exercise_id}.py"


def ensure_file(path: Path, starter: str, title: str = "") -> bool:
    """Create the learner's file from the starter code. Never overwrites existing work. Returns True if created."""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    header = f"# {title}\n# Your work (kept only on this PC). Edit, save, then press 'Run checks' in Lumen.\n\n" if title else ""
    path.write_text(header + (starter.rstrip() + "\n" if starter else ""), encoding="utf-8")
    return True


def all_passed(run: dict) -> bool:
    """A run counts as passed when every check passed and nothing raised (also for runs stored by older versions)."""
    return bool(run["total"]) and run["passed"] == run["total"] and not run.get("error")


def run_checks(path: Path, checks: list[dict], timeout: int = TIMEOUT_S) -> dict:
    """Run the checks against the learner's file. Returns {passed, total, results[], error, output}."""
    total = len(checks)
    if not path.exists():
        return {"passed": 0, "total": total, "results": [], "error": "Your file doesn't exist yet: press 'Create my file' first.", "output": ""}
    payload = json.dumps({"path": str(path), "checks": checks, "marker": _MARKER})
    env = {**os.environ, "MPLBACKEND": "Agg"}  # plotting exercises draw off-screen: no windows pop up during checks
    try:
        proc = subprocess.run([sys.executable, "-c", _RUNNER], input=payload, capture_output=True, text=True,
                              timeout=timeout, cwd=str(path.parent), env=env)
    except subprocess.TimeoutExpired:
        return {"passed": 0, "total": total, "results": [], "output": "",
                "error": f"Your code took longer than {timeout} s. Check for an endless loop or a very slow computation."}
    try:
        data = json.loads(proc.stdout.rpartition(_MARKER)[2].splitlines()[0])  # learner output may follow (atexit, threads)
    except (IndexError, json.JSONDecodeError):
        return {"passed": 0, "total": total, "results": [], "output": "", "error": (proc.stderr or "The checker failed.")[-1500:]}
    data["passed"] = sum(1 for r in data["results"] if r["ok"])
    data["total"] = total
    return data
