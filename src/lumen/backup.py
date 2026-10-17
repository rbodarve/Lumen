"""Personal backups on this disk (never uploaded): progress database, notes, problem reports, course content."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

from lumen.content import Course
from lumen.db import Database, local_date


def reports_markdown(db: Database, course: Course) -> str:
    """Open problem reports as Markdown, for the next content session to work through."""
    rows = db.open_error_reports()
    out = [f"# Open problem reports ({len(rows)})\n"]
    for r in rows:
        title = getattr(course.lesson(r["lesson_id"]), "title", r["lesson_id"])
        out.append(f"## {title}\n\n- lesson id: `{r['lesson_id']}`\n- report #{r['id']}, {local_date(r['created_at'])}\n\n{r['body']}\n")
    return "\n".join(out)


def make_backup(db: Database, course: Course, content_dir: Path, dest_root: Path, stamp: str | None = None) -> dict[str, Path]:
    stamp = stamp or datetime.now().strftime("%Y%m%d-%H%M")
    dest_root.mkdir(parents=True, exist_ok=True)
    files = {"database": dest_root / f"lumen-{stamp}.db", "notes": dest_root / f"notes-{stamp}.md",
             "reports": dest_root / f"reports-{stamp}.md", "content": dest_root / f"content-{stamp}"}
    db.backup_to(files["database"])
    notes = db.all_notes()
    md = [f"# Lumen notes, backed up {stamp}\n"]
    for n in notes:
        md.append(f"## {getattr(course.lesson(n['lesson_id']), 'title', n['lesson_id'])}\n\n{n['body']}\n")
    files["notes"].write_text("\n".join(md), encoding="utf-8")
    files["reports"].write_text(reports_markdown(db, course), encoding="utf-8")
    shutil.copytree(content_dir, files["content"], dirs_exist_ok=True)
    return files
