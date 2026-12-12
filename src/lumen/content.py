"""Load course content: resources.yaml, curriculum.yaml and lesson files. No Qt here (testable)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from lumen import paths
from lumen.study import Card, Question

LESSON_FILE = re.compile(r"^\d{2}-[a-z0-9-]+\.md$")
QTYPES = {"mcq", "multi", "short"}


@dataclass
class Lesson:
    id: str
    title: str
    week: int
    order: int
    body: str
    path: Path
    minutes: int = 0
    objectives: list[str] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)
    verified: bool = False
    questions: list[Question] = field(default_factory=list)
    cards: list[Card] = field(default_factory=list)
    exercises: list[Exercise] = field(default_factory=list)


@dataclass
class Exercise:
    id: str
    title: str
    prompt: str          # Markdown
    hints: list[str]     # Markdown, revealed one at a time
    solution: str        # Markdown, hidden until clicked
    minutes: int = 0
    starter: str = ""    # optional starter code for an auto-checked exercise
    checks: list[dict] = field(default_factory=list)  # [{name, code}] run by lumen.checker

    @property
    def auto_checked(self) -> bool:
        return bool(self.checks)


@dataclass
class CoreItem:
    id: str
    scope: str
    est_hours: float
    dated: bool = False
    online_or_pending: bool = False


@dataclass
class Week:
    number: int
    title: str
    topics: list[str]
    core: list[CoreItem]
    optional: list[str]
    core_hours: float
    lessons: list[Lesson] = field(default_factory=list)


@dataclass
class Course:
    weeks: list[Week]
    resources: dict[str, dict]
    principles: list[str]
    budget: dict
    problems: list[str]
    name: str = ""
    intro: str = ""
    badge: str = ""  # two letters for the emblem; empty: taken from the name
    content_dir: Path | None = None

    def lesson(self, lesson_id: str) -> Lesson | None:
        return next((l for w in self.weeks for l in w.lessons if l.id == lesson_id), None)

    @property
    def lessons(self) -> list[Lesson]:
        return [l for w in self.weeks for l in w.lessons]


def split_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    parts = text.split("\n---", 1)
    if len(parts) < 2:
        return {}, text
    meta = yaml.safe_load(parts[0][3:]) or {}
    body = parts[1].split("\n", 1)[1] if "\n" in parts[1] else ""
    return meta, body.lstrip("\n")


def load_lesson(path: Path) -> Lesson:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"))
    missing = [k for k in ("id", "title", "week", "order") if k not in meta]
    if missing:
        raise ValueError(f"{path.name}: missing front matter {missing}")
    return Lesson(id=str(meta["id"]), title=str(meta["title"]), week=int(meta["week"]), order=int(meta["order"]),
                  body=body, path=path, minutes=int(meta.get("minutes", 0) or 0),
                  objectives=list(meta.get("objectives") or []), sources=list(meta.get("sources") or []),
                  verified=bool(meta.get("verified", False)))


def load_quiz(path: Path, lesson_id: str) -> list[Question]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out, ids = [], set()
    for q in data.get("questions", []):
        qid, qtype = str(q["id"]), q.get("type", "mcq")
        if qid in ids:
            raise ValueError(f"duplicate question id {qid!r}")
        if qtype not in QTYPES:
            raise ValueError(f"{qid}: unknown type {qtype!r}")
        choices = [str(c) for c in q.get("choices", [])]
        ans = q["answer"]
        if qtype == "mcq" and not (isinstance(ans, int) and 0 <= ans < len(choices)):
            raise ValueError(f"{qid}: mcq answer must be a choice index")
        if qtype == "multi" and not (isinstance(ans, list) and ans and all(isinstance(a, int) and 0 <= a < len(choices) for a in ans)):
            raise ValueError(f"{qid}: multi answer must be a list of choice indexes")
        if qtype == "short":
            ans = [str(a) for a in (ans if isinstance(ans, list) else [ans])]
        ids.add(qid)
        out.append(Question(id=qid, lesson_id=lesson_id, type=qtype, prompt=str(q["prompt"]), choices=choices,
                            answer=ans, explain=str(q.get("explain", "")), source=q.get("source")))
    return out


def load_cards(path: Path, lesson_id: str) -> list[Card]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out, ids = [], set()
    for c in data.get("cards", []):
        cid = str(c["id"])
        if cid in ids:
            raise ValueError(f"duplicate card id {cid!r}")
        ids.add(cid)
        out.append(Card(id=cid, lesson_id=lesson_id, front=str(c["front"]), back=str(c["back"])))
    return out


def load_exercises(path: Path, lesson_id: str) -> list[Exercise]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out, ids = [], set()
    for x in data.get("exercises", []):
        eid = str(x["id"])
        if eid in ids:
            raise ValueError(f"duplicate exercise id {eid!r}")
        ids.add(eid)
        checks = []
        for n, c in enumerate(x.get("checks", []) or [], 1):
            if isinstance(c, str):
                c = {"name": f"check {n}", "code": c}
            if not str(c.get("code", "")).strip():
                raise ValueError(f"{eid}: check {n} has no code")
            compile(str(c["code"]), f"{eid}-check{n}", "exec")  # syntax errors surface at load time, not mid-study
            checks.append({"name": str(c.get("name", f"check {n}")), "code": str(c["code"])})
        out.append(Exercise(id=eid, title=str(x.get("title", eid)), prompt=str(x["prompt"]),
                            hints=[str(h) for h in x.get("hints", [])], solution=str(x.get("solution", "")),
                            minutes=int(x.get("minutes", 0) or 0), starter=str(x.get("starter", "") or ""), checks=checks))
    return out


def load_course(content_dir: Path | None = None) -> Course:
    content_dir = content_dir or paths.CONTENT
    resources = {r["id"]: r for r in yaml.safe_load((content_dir / "resources.yaml").read_text(encoding="utf-8"))["resources"]}
    cur = yaml.safe_load((content_dir / "curriculum.yaml").read_text(encoding="utf-8"))
    problems: list[str] = []
    weeks = []
    for w in cur["weeks"]:
        core = [CoreItem(id=c["id"], scope=c.get("scope", ""), est_hours=float(c.get("est_hours", 0)),
                         dated=bool(c.get("dated")), online_or_pending=bool(c.get("online_or_pending"))) for c in w["core"]]
        for rid in [c.id for c in core] + list(w.get("optional", [])):
            if rid not in resources:
                problems.append(f"week {w['week']}: unknown resource id {rid!r}")
        weeks.append(Week(number=int(w["week"]), title=w["title"], topics=list(w.get("topics", [])), core=core,
                          optional=list(w.get("optional", [])), core_hours=float(w.get("core_hours_est", 0))))
    by_num = {w.number: w for w in weeks}
    seen: set[str] = set()
    for d in sorted(content_dir.glob("week-*")):
        for f in sorted(d.iterdir()):
            if not LESSON_FILE.match(f.name):
                continue
            try:
                lesson = load_lesson(f)
            except Exception as e:  # keep the app usable; report the broken file
                problems.append(f"{f.relative_to(content_dir)}: {e}")
                continue
            if lesson.id in seen:
                problems.append(f"duplicate lesson id {lesson.id!r}")
                continue
            seen.add(lesson.id)
            for s in lesson.sources:
                if s.get("id") not in resources:
                    problems.append(f"{lesson.id}: unknown source id {s.get('id')!r}")
            for suffix, loader, attr in ((".quiz.yaml", load_quiz, "questions"), (".cards.yaml", load_cards, "cards"),
                                         (".exercises.yaml", load_exercises, "exercises")):
                side = f.with_name(f.stem + suffix)
                if side.exists():
                    try:
                        setattr(lesson, attr, loader(side, lesson.id))
                    except Exception as e:
                        problems.append(f"{side.relative_to(content_dir)}: {e}")
            if lesson.week in by_num:
                by_num[lesson.week].lessons.append(lesson)
            else:
                problems.append(f"{lesson.id}: week {lesson.week} not in curriculum")
    for w in weeks:
        w.lessons.sort(key=lambda l: (l.order, l.id))
    return Course(weeks=weeks, resources=resources, principles=list(cur.get("principles", [])),
                  budget=dict(cur.get("budget", {})), problems=problems, name=str(cur.get("name", content_dir.name)),
                  intro=str(cur.get("intro", "")), badge=str(cur.get("badge") or ""), content_dir=content_dir)


def list_curricula() -> list[str]:
    """Ids of every curriculum: each folder under content/ that has a curriculum.yaml."""
    return [f.parent.name for f in sorted(paths.CURRICULA.glob("*/curriculum.yaml"))]
