"""Open the next DLAI pages from sources/dlai-print-to-pdf.md, one at a time, for you to save with Print to PDF.
For each page: it opens in your browser, and the full save path is copied to the clipboard.
In the browser: Ctrl+P -> Save as PDF -> Save -> paste the path as the file name. Then press Enter here.
This only opens pages you save by hand; it never downloads anything itself (DLAI terms).
Afterwards run tools/dlai_tick_saved.py to tick the saved pages.
Usage: conda run --no-capture-output -n datasci python tools/dlai_open_batch.py [how many, default 10]
"""
import re
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINE = re.compile(r"^- \[ \] (\S+) -> `([^`]+)`$")


if __name__ == "__main__":  # dlai_tick_saved.py imports LINE
    todo = []
    for line in (ROOT / "sources/dlai-print-to-pdf.md").read_text(encoding="utf-8").splitlines():
        m = LINE.match(line)
        if m and not (ROOT / m.group(2)).exists():
            todo.append((m.group(1), ROOT / m.group(2)))

    batch = todo[: int(sys.argv[1]) if len(sys.argv) > 1 else 10]
    print(f"{len(todo)} pages left; opening {len(batch)}.")
    for i, (url, target) in enumerate(batch, 1):
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run("clip", input=str(target).encode("utf-16-le"), check=True)  # Windows clipboard
        webbrowser.open_new_tab(url)
        input(f"[{i}/{len(batch)}] {target.name} (path copied). Save it, then press Enter... ")
        if not target.exists():
            print("  not found at that path; it stays on the list.")
    print("Done. Now run tools/dlai_tick_saved.py.")
