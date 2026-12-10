"""Set each week's core_hours_est in a curriculum.yaml to the sum of its core est_hours (text edit, keeps comments).
Usage: PYTHONPATH=. conda run -n datasci python tools/sum_core_hours.py content/<curriculum>/curriculum.yaml
"""
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
weeks = re.split(r"(?m)^(?=- week: )", text)
out = [weeks[0]]
for w in weeks[1:]:
    total = round(sum(float(h) for h in re.findall(r"(?m)^    est_hours: ([\d.]+)$", w)), 1)
    out.append(re.sub(r"(?m)^(  core_hours_est: )[\d.]+$", rf"\g<1>{total}", w))
    print(re.search(r"- week: (\d+)", w).group(1), total)
path.write_bytes("".join(out).encode("utf-8"))  # bytes: keep LF line endings on Windows
