"""Convert and map every downloaded resource (no AI, free). Replaces convert_pdfs.sh + build_maps.py.

For each resource in content/*/resources.yaml (every curriculum) with downloaded: true and a local_file:
  sources/text/<id>.txt      plain text with location markers (=== PAGE n === or === FILE path ===)
  sources/maps/<id>.map.txt  headings with their page or file, for picking just the parts a lesson needs
  sources/index.yaml         id -> text, map, size, method
Handles: PDF (bookmarks, else font-size headings), HTML books, Markdown/MDX/TXT, Jupyter notebooks, folders of these (PDFs too).
Private working input only. Re-run any time (e.g. after downloading the DeepLearning.AI PDFs):
  conda run -n datasci python sources/build_sources.py
"""
import collections, html, json, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
TEXT, MAPS = ROOT / "sources/text", ROOT / "sources/maps"
TEXT_EXT = {".md", ".mdx", ".txt", ".rst"}
SKIP_DIRS = {".git", "node_modules", "img", "images", "assets", "_images", "_static", "_sphinx_design_static", "javascripts", "overrides", "hooks", "_sources", ".well-known", "community"}


# ---------- PDF ----------
def pdf_text(p: Path) -> str:
    raw = subprocess.run(["pdftotext", "-q", "-layout", str(p), "-"], capture_output=True, text=True, errors="replace").stdout
    pages = raw.split("\f")
    return "\n".join(f"=== PAGE {i} ===\n{t.rstrip()}" for i, t in enumerate(pages, 1) if t.strip() or i == 1)


def pdf_map(p: Path) -> list[str]:
    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-q", "-stdout", str(p)], capture_output=True, text=True, errors="replace").stdout
    m = re.search(r"<outline>(.*)</outline>", xml, re.S)
    if m:  # the PDF's own bookmarks
        out, depth = [], -1
        for tok in re.finditer(r'<outline>|</outline>|<item page="(\d+)">(.*?)</item>', "<outline>" + m.group(1) + "</outline>", re.S):
            t = tok.group(0)
            if t == "<outline>": depth += 1
            elif t == "</outline>": depth -= 1
            elif depth <= 2:
                out.append(f"p.{int(tok.group(1)):<4} {'  ' * depth}{html.unescape(re.sub('<[^>]+>', '', tok.group(2))).strip()}")
        if len(out) >= 3:
            return out
    # no bookmarks: headings = short lines in a clearly larger font than the body text
    sizes = {f.group(1): float(f.group(2)) for f in re.finditer(r'<fontspec id="(\d+)" size="([\d.]+)"', xml)}
    items, counts = [], collections.Counter()
    for pg in re.finditer(r'<page number="(\d+)"(.*?)</page>', xml, re.S):
        for t in re.finditer(r'<text [^>]*font="(\d+)"[^>]*>(.*?)</text>', pg.group(2), re.S):
            s = sizes.get(t.group(1), 0); txt = html.unescape(re.sub("<[^>]+>", "", t.group(2))).strip()
            counts[s] += len(txt)
            items.append((int(pg.group(1)), s, txt))
    if not counts: return []
    body = counts.most_common(1)[0][0]
    out, seen = [], set()
    for page, s, txt in items:
        if s >= body * 1.25 and 3 <= len(txt) <= 100 and not re.fullmatch(r"[\d\W]+", txt) and txt not in seen:
            seen.add(txt); out.append(f"p.{page:<4} {txt}")
    return out


# ---------- HTML ----------
class _H(HTMLParser):
    def __init__(self):
        super().__init__(); self.text, self.heads, self._h, self._skip = [], [], None, 0
    def handle_starttag(self, tag, a):
        if tag in ("script", "style", "nav", "footer", "header"): self._skip += 1
        if tag in ("h1", "h2", "h3"): self._h, self._buf = tag, []
    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "header") and self._skip: self._skip -= 1
        if tag == self._h:
            h = " ".join("".join(self._buf).split()).rstrip("#¶ ").strip()
            if h: self.heads.append((int(tag[1]) - 1, h))
            self._h = None
    def handle_data(self, d):
        if self._skip: return
        if self._h: self._buf.append(d)
        self.text.append(d)


def html_file(p: Path):
    h = _H(); h.feed(p.read_text(encoding="utf-8", errors="replace"))
    return re.sub(r"\n\s*\n+", "\n\n", "".join(h.text)).strip(), h.heads


# ---------- Markdown / notebooks ----------
def md_file(p: Path):
    t = p.read_text(encoding="utf-8", errors="replace")
    heads, fence = [], False
    for line in t.splitlines():
        if line.lstrip().startswith("```"): fence = not fence
        m = None if fence else re.match(r"^(#{1,3})\s+(.+)", line)
        if m: heads.append((len(m.group(1)) - 1, re.sub(r"[`*_]|\{#.*\}", "", m.group(2)).strip()))
    return t, heads


def ipynb_file(p: Path):
    nb = json.loads(p.read_text(encoding="utf-8", errors="replace"))
    parts, heads = [], []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        if c.get("cell_type") == "markdown":
            parts.append(src)
            heads += md_file_str(src)
        elif c.get("cell_type") == "code":
            parts.append("```python\n" + src + "\n```")
    return "\n\n".join(parts), heads


def md_file_str(s):
    return [(len(m.group(1)) - 1, m.group(2).strip()) for m in re.finditer(r"^(#{1,3})\s+(.+)$", s, re.M)]


def one_file(p: Path):
    suf = p.suffix.lower()
    if suf in TEXT_EXT: return md_file(p)
    if suf in (".html", ".htm"): return html_file(p)
    if suf == ".ipynb": return ipynb_file(p)
    if suf == ".pdf":  # inside a folder (e.g. course slides): no PAGE markers, or search would lose the FILE location
        return re.sub(r"^=== PAGE \d+ ===$", "", pdf_text(p), flags=re.M), [(0, h) for h in pdf_map(p)]
    return None


def folder(d: Path):
    files = sorted(f for f in d.rglob("*") if f.is_file() and not (set(f.relative_to(d).parts[:-1]) & SKIP_DIRS)
                   and f.suffix.lower() in TEXT_EXT | {".html", ".htm", ".ipynb", ".pdf"}
                   and f.name not in ("search.html", "genindex.html", "blank.html"))
    texts, lines = [], []
    for f in files:
        r = one_file(f)
        if not r: continue
        t, heads = r
        rel = str(f.relative_to(d))
        texts.append(f"=== FILE {rel} ===\n{t}")
        lines += [f"{rel:<50} {'  ' * lvl}{h}" for lvl, h in heads] or [f"{rel}"]
    return "\n\n".join(texts), lines, len(files)


# ---------- main ----------
def convert(r):
    lf = ROOT / r["local_file"]
    if lf.name == "index.html" and lf.parent.is_dir():  # an HTML book: use the whole folder
        lf = lf.parent
    if lf.is_dir():
        t, m, n = folder(lf); return t, m, f"folder ({n} files)"
    if lf.suffix.lower() == ".pdf":
        return pdf_text(lf), pdf_map(lf), "pdf"
    res = one_file(lf)
    if res:
        t, heads = res
        return t, [f"{'  ' * lvl}{h}" for lvl, h in heads], lf.suffix.lower().lstrip(".")
    return None


def main():
    TEXT.mkdir(parents=True, exist_ok=True); MAPS.mkdir(parents=True, exist_ok=True)
    res = [r for f in sorted(ROOT.glob("content/*/resources.yaml")) for r in yaml.safe_load(f.open())["resources"]]
    index, fails, skipped = {}, [], 0
    for r in res:
        if not (r.get("downloaded") and r.get("local_file")):
            skipped += 1; continue
        if not (ROOT / r["local_file"]).exists():
            fails.append((r["id"], "file missing")); continue
        try:
            out = convert(r)
        except Exception as e:
            fails.append((r["id"], f"{type(e).__name__}: {str(e)[:60]}")); continue
        if not out:
            fails.append((r["id"], "unsupported type")); continue
        text, mp, method = out
        (TEXT / f"{r['id']}.txt").write_text(text, encoding="utf-8")
        (MAPS / f"{r['id']}.map.txt").write_text("\n".join(mp) + "\n", encoding="utf-8")
        index[r["id"]] = {"text": f"sources/text/{r['id']}.txt", "map": f"sources/maps/{r['id']}.map.txt",
                          "words": len(text.split()), "map_entries": len(mp), "method": method}
    (ROOT / "sources/index.yaml").write_text(
        "# Generated by sources/build_sources.py. Do not edit by hand.\n" + yaml.safe_dump(index, sort_keys=True, width=120), encoding="utf-8")
    words = sum(v["words"] for v in index.values())
    print(f"converted {len(index)} resources ({words:,} words) | skipped {skipped} (online-only or not downloaded) | failed {len(fails)}")
    for i, why in fails: print(f"  FAIL {i}: {why}")
    thin = [(k, v["map_entries"]) for k, v in index.items() if v["map_entries"] < 3]
    print(f"maps with fewer than 3 entries: {len(thin)}", [k for k, _ in thin][:15])
    print("methods:", dict(collections.Counter(v["method"].split(" ")[0] for v in index.values())))


if __name__ == "__main__":
    sys.exit(main())
