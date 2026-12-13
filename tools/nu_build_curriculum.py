"""Write content/nu-cs/resources.yaml + curriculum.yaml from library/nu-cs/ (made by tools/nu_import.py).
Packs each subject's files, in NU week order, into Lumen weeks of about 6 core hours (the ai-ml-engineering pace).
Study time: 3 min per PDF page (slides/notes), 1.5 min per notebook cell, 1 min per 20 lines of code.
The student's own submissions (file name contains their surname) are not core reading.
  PYTHONPATH=. conda run -n datasci python tools/nu_build_curriculum.py
"""
import hashlib, json, re, subprocess
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
LIB, OUT = ROOT / "library/nu-cs", ROOT / "content/nu-cs"
TARGET, MAX, NEW_SUBJECT_MIN = 360, 400, 270  # minutes: aim, hard cap, close a week before a new subject if this full
BOOK_PAGES = 120
TAIL_MIN = 120  # a last week shorter than this joins the week before
OWN = "odarve"
TITLES = {
    "ccprgg2l": "Intermediate Programming (Java)", "cthasopl": "Computer Hardware, Software and Peripherals",
    "ccobjprg": "Object-Oriented Programming", "ccmaclrl": "Machine Learning", "ccrnflrl": "Reinforcement Learning",
    "ccopsysl": "Operating Systems", "ccadmacl": "Advanced Machine Learning", "ccsfen2l": "Software Engineering 2",
    "ctinfmgl": "Information Management", "ccdeplrl": "Deep Learning", "ccinthci": "Human-Computer Interaction",
    "ctbasntl": "Basic Networking", "ccdatscl": "Data Science", "ctapdevl": "Applications Development",
    "ctinassl": "Information Assurance and Security",
}


def pdf_pages(f: Path) -> tuple[int, bool]:
    """(pages, landscape): landscape pages are slides."""
    info = subprocess.run(["pdfinfo", str(f)], capture_output=True, text=True, errors="replace").stdout
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    s = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", info, re.M)
    return (int(m.group(1)) if m else 0), bool(s and float(s.group(1)) > float(s.group(2)))


def is_book(f: Path) -> bool:  # a whole textbook in the course folder: reference, not weekly reading
    pages, landscape = pdf_pages(f) if f.suffix.lower() == ".pdf" else (0, True)
    return not landscape and pages > BOOK_PAGES


def minutes(f: Path) -> float:
    suf = f.suffix.lower()
    if suf == ".pdf":
        pages, landscape = pdf_pages(f)
        return (1.5 if landscape else 3) * pages
    if suf == ".ipynb":
        return 1.5 * len(json.loads(f.read_text(encoding="utf-8", errors="replace"))["cells"])
    if suf in (".java", ".py", ".sql"):
        return len(f.read_text(encoding="utf-8", errors="replace").splitlines()) / 20
    return 0  # .txt/.md: drafts and notes, not timed


def week_key(rel: Path):  # natural order: "Week 10" after "Week 9", "10 - Topic" after "2 - Topic"
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", rel.as_posix())]


def topic(f: Path) -> str:
    s = re.sub(r"[_\-]+", " ", f.stem)
    s = re.sub(r"^\(?\d+[.)]?\s*|[()]", "", s).strip()
    return s[:1].upper() + s[1:]


def unique(files: list[Path]) -> list[Path]:
    """Drop exact copies, and dated copies of one file ("X_2024-12-06.pdf", "X_2025-03-20.pdf": keep the newest)."""
    newest = {}
    for f in sorted(files):
        newest[(f.parent, re.sub(r"[_ -]\d{4}-\d{2}-\d{2}$", "", f.stem), f.suffix.lower())] = f
    seen, out = set(), []
    for f in sorted(newest.values()):
        h = hashlib.md5(f.read_bytes()).hexdigest()
        if h not in seen:
            seen.add(h); out.append(f)
    return out


units, books = [], {}  # units: (code, rel path, minutes); books: code -> [resource]
dirs = sorted(d for d in LIB.iterdir() if d.is_dir())
for d in dirs:
    code = d.name.split("-", 1)[1]
    files = unique([f for f in d.rglob("*") if f.is_file() and OWN not in f.name.lower()])
    for f in sorted(files, key=lambda f: week_key(f.relative_to(d))):
        if is_book(f):
            books.setdefault(code, []).append({
                "id": f"nu-{code}-book-{len(books.get(code, [])) + 1}", "title": f.stem.replace("-", " ").replace("_", " "),
                "author": "textbook in the NU course folder", "role": "reference", "format": "pdf",
                "local_file": f.relative_to(ROOT).as_posix(), "downloaded": True})
            continue
        m = minutes(f)
        if m >= 1:
            units.append((code, f.relative_to(d), max(m, 5)))

weeks, cur, cur_min = [], [], 0.0
for code, rel, m in units:
    new_subject = cur and cur[-1][0] != code
    if cur and (cur_min + m > MAX or (new_subject and cur_min >= NEW_SUBJECT_MIN)):
        weeks.append(cur); cur, cur_min = [], 0.0
    cur.append((code, rel, m)); cur_min += m
if cur and weeks and cur_min < TAIL_MIN:
    weeks[-1] += cur
elif cur:
    weeks.append(cur)

parts = {}  # code -> number of weeks it appears in
for w in weeks:
    for code in dict.fromkeys(u[0] for u in w):
        parts[code] = parts.get(code, 0) + 1
seen, res_weeks, cur_out = {}, {}, []
for n, w in enumerate(weeks, 1):
    core, titles, topics = [], [], []
    for code in dict.fromkeys(u[0] for u in w):
        mine = [u for u in w if u[0] == code]
        seen[code] = seen.get(code, 0) + 1
        res_weeks.setdefault(code, []).append(n)
        name = TITLES.get(code, code.upper())
        titles.append(name + (f" ({seen[code]}/{parts[code]})" if parts[code] > 1 else ""))
        core.append({"id": f"nu-{code}", "scope": "; ".join(str(u[1]).replace("\\", "/") for u in mine),
                     "est_hours": round(sum(u[2] for u in mine) / 60, 2)})
        topics += [topic(u[1]) for u in mine if u[1].suffix.lower() in (".pdf", ".ipynb")]
    cur_out.append({"week": n, "title": " + ".join(titles), "topics": list(dict.fromkeys(topics))[:8],
                    "core_hours_est": round(sum(u[2] for u in w) / 60, 1), "core": core,
                    "optional": [b["id"] for code in dict.fromkeys(u[0] for u in w) for b in books.get(code, [])]})

resources = [{"id": f"nu-{d.name.split('-', 1)[1]}", "title": f"{TITLES.get(d.name.split('-', 1)[1], d.name)} "
              f"({d.name.split('-', 1)[1].upper()})", "author": "National University course materials",
              "role": "offline_reading", "format": "folder (PDF notes and slides, notebooks, code)",
              "local_file": f"library/nu-cs/{d.name}", "downloaded": True,
              "weeks": res_weeks.get(d.name.split("-", 1)[1], [])} for d in dirs]
resources += [dict(b, weeks=res_weeks.get(code, [])) for code, bs in books.items() for b in bs]

OUT.mkdir(parents=True, exist_ok=True)
head = "# Generated by tools/nu_build_curriculum.py from library/nu-cs/. Personal course copies, never committed.\n"
(OUT / "resources.yaml").write_text(head + yaml.safe_dump({"resources": resources}, sort_keys=False, allow_unicode=True,
                                                            width=120), encoding="utf-8")
cur_yaml = {
    "version": 1, "name": "NU Computer Science", "badge": "NU",
    "intro": "The 15 Computer Science subjects of NU 2023-2026, in the order you took them. "
             "About 6 hours of your course files per week; no end date.",
    "updated": "2026-12-12",
    "budget": {"hours_per_day": 3, "study_days_per_week": 6, "hours_per_week": 18,
               "split": {"lumen_lessons": 4, "external_core_resources": 6, "exercises": 5, "quizzes_flashcards_review": 3}},
    "principles": [
        "Core = your NU course files for the week (~6 h). Weeks follow NU term order; no end date.",
        "Lessons are original explanations that cite the course files by file and page; never copy slide text.",
        "Examples use 2026 tools where the course used older ones (Python 3.12, current Java LTS, PyTorch).",
    ],
    "weeks": cur_out,
}
(OUT / "curriculum.yaml").write_text(head + yaml.safe_dump(cur_yaml, sort_keys=False, allow_unicode=True, width=120),
                                     encoding="utf-8")
print(f"{len(units)} files -> {len(cur_out)} weeks")
for w in cur_out:
    print(f"week {w['week']:>2}: {w['core_hours_est']:>4} h  {w['title']}")
