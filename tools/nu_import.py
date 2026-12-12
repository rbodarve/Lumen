"""Copy the NU CS course files into library/nu-cs/ (git-ignored; personal study copies).
Office files become PDFs (LibreOffice, headless) so the app can show them; notebooks and code are copied.
Videos, images, datasets, archives and binaries are skipped. Re-runs skip files already done.
  PYTHONPATH=. conda run -n datasci python tools/nu_import.py
"""
import shutil, subprocess
from pathlib import Path

SRC = Path("D:/College NU")
DEST = Path(__file__).resolve().parent.parent / "library/nu-cs"
SOFFICE = "C:/Program Files/LibreOffice/program/soffice.exe"
SUBJECTS = [  # NU term order; within a term, prerequisites first
    "1st Year/2nd Sem/COM231 - CCPRGG2L", "1st Year/2nd Sem/COM231 - CTHASOPL",
    "1st Year/3rd Sem/COM231 - CCOBJPRG",
    "2nd Year/1st Sem/COM222ML - CCMACLRL", "2nd Year/1st Sem/COM211ML - CCRNFLRL", "2nd Year/1st Sem/COM223 - CCOPSYSL",
    "2nd Year/2nd Sem/COM221ML - CCADMACL", "2nd Year/2nd Sem/COM223 - CCSFEN2L", "2nd Year/2nd Sem/COM231 - CTINFMGL",
    "2nd Year/3rd Sem/COM221ML - CCDEPLRL", "2nd Year/3rd Sem/COM223 - CCINTHCI", "2nd Year/3rd Sem/COM231 - CTBASNTL",
    "3rd Year/2nd Sem/COM221 - CCDATSCL", "3rd Year/2nd Sem/COM231 - CTAPDEVL", "3rd Year/2nd Sem/COM231 - CTINASSL",
]
COPY = {".pdf", ".ipynb", ".py", ".java", ".md", ".txt", ".sql"}
CONVERT = {".pptx", ".ppt", ".docx", ".doc"}

for n, rel in enumerate(SUBJECTS, 1):
    src = SRC / rel
    out = DEST / f"{n:02d}-{rel.split(' - ')[1].lower()}"
    todo: dict[Path, list[Path]] = {}  # destination folder -> office files to convert there
    copied = 0
    for f in sorted(src.rglob("*")):
        suf = f.suffix.lower()
        if not f.is_file() or f.name.startswith("~$") or ".ipynb_checkpoints" in f.parts:
            continue
        target = out / f.relative_to(src)
        if suf in COPY and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
            copied += 1
        elif suf in CONVERT and not target.with_suffix(".pdf").exists():
            todo.setdefault(target.parent, []).append(f)
    for folder, files in todo.items():
        folder.mkdir(parents=True, exist_ok=True)
        subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", str(folder), *map(str, files)],
                       capture_output=True, timeout=1800)
    pdfs = sum(1 for _ in out.rglob("*.pdf"))
    print(f"{out.name}: copied {copied}, converted {sum(map(len, todo.values()))}, PDFs now {pdfs}", flush=True)
