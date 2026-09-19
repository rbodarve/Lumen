"""Load course content: resources.yaml, curriculum.yaml and lesson files. No Qt here (testable)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from lumen import paths

LESSON_FILE = re.compile(r"^\d{2}-[a-z0-9-]+\.md$")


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
            if lesson.week in by_num:
                by_num[lesson.week].lessons.append(lesson)
            else:
                problems.append(f"{lesson.id}: week {lesson.week} not in curriculum")
    for w in weeks:
        w.lessons.sort(key=lambda l: (l.order, l.id))
    return Course(weeks=weeks, resources=resources, principles=list(cur.get("principles", [])),
                  budget=dict(cur.get("budget", {})), problems=problems)
