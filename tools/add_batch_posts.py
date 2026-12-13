"""Add KEEP posts from sources/the-batch-reviewed.txt to content/dlai as resources + core items (text edits).
Module and date come from sources/the-batch-shortlist.md. Posts already in resources.yaml are skipped,
so the script can run after every review round. Then run tools/sum_core_hours.py on the curriculum.
Usage: PYTHONPATH=. conda run -n datasci python tools/add_batch_posts.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES, CUR = ROOT / "content/dlai/resources.yaml", ROOT / "content/dlai/curriculum.yaml"
HEADER = "  # ---------- The Batch research summaries (online; save with Print to PDF for offline) ----------"


def q(s: str) -> str:  # a YAML double-quoted scalar; JSON strings are valid YAML
    return json.dumps(s, ensure_ascii=False)


meta = {}  # slug -> (module, date)
for line in (ROOT / "sources/the-batch-shortlist.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^(\d+) \| (\S+) \| (\S+) \| ", line)
    if m:
        meta[m.group(3)] = (int(m.group(1)), m.group(2))

res, cur = RES.read_text(encoding="utf-8"), CUR.read_text(encoding="utf-8")
new_res, new_core = [], {}  # module -> core item lines
for line in (ROOT / "sources/the-batch-reviewed.txt").read_text(encoding="utf-8").splitlines():
    if not line.startswith("KEEP|"):
        continue
    _, slug, title, minutes, scope = line.split("|", 4)
    rid = f"tb-{slug}"
    if f"- id: {rid}\n" in res:
        continue
    module, day = meta[slug]
    new_res += [f"  - id: {rid}", f"    weeks: [{module}]", f"    title: {q(title)}",
                '    provider: "DeepLearning.AI (The Batch)"', "    role: further_reading", "    format: web article",
                f"    url: https://www.deeplearning.ai/the-batch/{slug}",
                f"    local_file: library/deeplearning-ai/the-batch/{slug}.pdf   # save with your browser's \"Print to PDF\"",
                f"    published: '{day}'", "    cost: free", "    downloaded: false", ""]
    item = [f"  - id: {rid}", f"    scope: {q(scope)}", f"    est_hours: {round(int(minutes) / 60, 2)}"]
    if day < "2024-01-01":
        item.append("    dated: true")
    new_core.setdefault(module, []).extend(item + ["    online_or_pending: true"])

if new_res:
    if HEADER not in res:
        res = res.rstrip("\n") + "\n\n" + HEADER + "\n"
    res = res.rstrip("\n") + "\n\n" + "\n".join(new_res).rstrip("\n") + "\n"
    RES.write_bytes(res.encode("utf-8"))
for module, lines in new_core.items():
    block = re.search(rf"(?ms)^- week: {module}\n.*?(?=^- week: |\Z)", cur)
    opt = block.group(0).rindex("  optional:")
    at = block.start() + opt
    cur = cur[:at] + "\n".join(lines) + "\n" + cur[at:]
CUR.write_bytes(cur.encode("utf-8"))
print(f"added {len(new_res) // 12} posts:", {m: len([x for x in v if x.startswith('  - id:')]) for m, v in new_core.items()})
