"""Tick DLAI pages you have saved: for every PDF that exists at its target path,
mark its line [x] in sources/dlai-print-to-pdf.md and set downloaded: true in content/dlai/resources.yaml.
Usage: PYTHONPATH=. conda run -n datasci python tools/dlai_tick_saved.py
"""
import re
from pathlib import Path

from dlai_open_batch import LINE

ROOT = Path(__file__).resolve().parents[1]
LIST, RES = ROOT / "sources/dlai-print-to-pdf.md", ROOT / "content/dlai/resources.yaml"

saved = set()
lines = LIST.read_text(encoding="utf-8").split("\n")
for i, line in enumerate(lines):
    m = LINE.match(line)
    if m and (ROOT / m.group(2)).is_file() and (ROOT / m.group(2)).stat().st_size > 0:
        lines[i] = "- [x]" + line[5:]
        saved.add(m.group(2))
LIST.write_bytes("\n".join(lines).encode("utf-8"))

res = RES.read_text(encoding="utf-8").split("\n")
current = None
for i, line in enumerate(res):
    if line.startswith("  - id: "):
        current = None
    m = re.match(r"^    local_file: (\S+)", line)
    if m:
        current = m.group(1)
    if current in saved and line == "    downloaded: false":
        res[i] = "    downloaded: true"
RES.write_bytes("\n".join(res).encode("utf-8"))

left = sum(1 for line in lines if line.startswith("- [ ] "))
print(f"ticked {len(saved)} new; {left} pages still to save.")
