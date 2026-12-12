"""Resource library helpers with no Qt: how to open each resource, folder listings, transcripts, notebooks."""
from __future__ import annotations

import json
import re
from pathlib import Path

from lumen import paths

VIEWABLE = {".pdf", ".html", ".htm", ".md", ".mdx", ".txt", ".ipynb", ".rst", ".java", ".py", ".sql"}  # code opens as text
SKIP_DIRS = {".git", "node_modules", "img", "images", "assets", "_images", "_static", "_sphinx_design_static",
             "javascripts", "overrides", "hooks", "_sources", ".well-known"}


def inside_root(p: Path) -> bool:
    """Only files under the project folder may be opened (links are built by us, but be strict anyway)."""
    try:
        p.resolve().relative_to(paths.ROOT.resolve())
        return True
    except ValueError:
        return False


def local_path(resource: dict) -> Path | None:
    lf = resource.get("local_file")
    if not (resource.get("downloaded") and lf):
        return None
    p = paths.ROOT / lf
    return p if p.exists() and inside_root(p) else None


def open_kind(p: Path) -> str:
    """How the app shows a local path: 'pdf', 'html' (load the file), 'markdown', 'notebook', 'text', 'folder'."""
    if p.is_dir():
        return "html" if (p / "index.html").exists() and not any(p.glob("*.md")) else "folder"
    suf = p.suffix.lower()
    return {".pdf": "pdf", ".html": "html", ".htm": "html", ".md": "markdown", ".mdx": "markdown", ".rst": "text",
            ".txt": "text", ".ipynb": "notebook"}.get(suf, "text")


def folder_files(d: Path, limit: int = 2000) -> list[Path]:
    out = []
    for f in sorted(d.rglob("*")):
        if len(out) >= limit:
            break
        rel_parts = f.relative_to(d).parts
        if f.is_file() and f.suffix.lower() in VIEWABLE and not (set(rel_parts[:-1]) & SKIP_DIRS):
            out.append(f)
    return out


def notebook_markdown(p: Path) -> str:
    nb = json.loads(p.read_text(encoding="utf-8", errors="replace"))
    parts = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        if c.get("cell_type") == "markdown":
            parts.append(src)
        elif c.get("cell_type") == "code" and src.strip():
            parts.append("```python\n" + src + "\n```")
    return "\n\n".join(parts)


def mdx_to_markdown(text: str) -> str:
    """MDX docs contain JSX components; drop import/export lines and component tags so the prose reads cleanly."""
    text = re.sub(r"^(import|export) .*$", "", text, flags=re.M)
    text = re.sub(r"</?[A-Z][A-Za-z0-9.]*(\s[^>]*)?/?>", "", text)
    return text


def transcript_files(resource: dict) -> list[Path]:
    """Transcript files saved for a video resource (single file, or a numbered series like 3b1b-linalg-01..16)."""
    tdir = paths.SOURCES / "transcripts"
    if resource.get("transcript_file"):
        p = paths.ROOT / resource["transcript_file"]
        return [p] if p.exists() else []
    m = re.search(r"sources/transcripts/([a-z0-9-]+?)(-NN)?\.txt", str(resource.get("transcripts", "")))
    if m:
        return sorted(tdir.glob(f"{m.group(1)}-*.txt")) if m.group(2) else [p for p in [tdir / f"{m.group(1)}.txt"] if p.exists()]
    rid = resource.get("id", "")
    p = tdir / f"{rid}.txt"  # e.g. umar-* once fetched
    return [p] if p.exists() else []
