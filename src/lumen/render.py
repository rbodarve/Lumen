"""Markdown -> a complete offline HTML page. No Qt here (testable).

Math: $inline$ and $$display$$ are protected from Markdown, then emitted as \\( \\) / \\[ \\] for the
bundled KaTeX auto-render. Code: fenced blocks highlighted by Pygments. Dollar signs inside code are
left alone. Only local assets are referenced; the web view also blocks any remote request (offline.py).
"""
from __future__ import annotations

import functools
import html
import re

import markdown
from pygments.formatters import HtmlFormatter

_FENCE = re.compile(r"(^|\n)(```|~~~)[^\n]*\n.*?\n\2[ \t]*(?=\n|$)", re.S)
_INLINE_CODE = re.compile(r"(`+)(?!`).+?(?<!`)\1", re.S)
_DISPLAY_MATH = re.compile(r"\$\$(.+?)\$\$", re.S)
_INLINE_MATH = re.compile(r"(?<![\\$\w])\$(?![\s$])([^\n$]+?)(?<![\s\\])\$(?![\w$])")

_FIRST_ITEM = re.compile(r"(?<=\S)\n {0,3}([-*]|(\d+)\.) +(?=\S)")  # a list item right under another line

_MD_EXTENSIONS = ["fenced_code", "codehilite", "tables", "toc", "sane_lists", "attr_list", "admonition"]
_MD_CONFIG = {"codehilite": {"css_class": "highlight", "guess_lang": False}}


def _protect(text: str) -> tuple[str, list[tuple[bool, str]]]:
    code: list[str] = []
    math: list[tuple[bool, str]] = []

    def stash_code(m: re.Match) -> str:
        code.append(m.group(0))
        return f"LUMENCODE{len(code) - 1}X"

    def stash_math(display: bool):
        def f(m: re.Match) -> str:
            math.append((display, m.group(1).strip()))
            return f"LUMENMATH{len(math) - 1}X"
        return f

    text = _FENCE.sub(stash_code, text)
    text = _INLINE_CODE.sub(stash_code, text)
    text = _DISPLAY_MATH.sub(stash_math(True), text)
    text = _INLINE_MATH.sub(stash_math(False), text)
    text = _separate_lists(text)  # while code is stashed, so code lines are never touched
    for i in range(len(code) - 1, -1, -1):  # restore code (nested placeholders resolve in reverse)
        text = text.replace(f"LUMENCODE{i}X", code[i])
    return text, math


def _separate_lists(text: str) -> str:
    """Markdown needs a blank line between a paragraph and a list; without one the items run into the paragraph.
    A number starts a list only if the next number follows: a wrapped sentence can also begin a line with "1. "."""
    blocks = text.split("\n\n")
    for n, block in enumerate(blocks):
        m = None if re.match(r"\s*([-*]|\d+\.) ", block) else _FIRST_ITEM.search(block)  # already a list: leave it
        if m and (not m[2] or re.search(rf"\n {{0,3}}{int(m[2]) + 1}\. ", block[m.end():])):
            blocks[n] = block[:m.start()] + "\n" + block[m.start():]
    return "\n\n".join(blocks)


@functools.lru_cache(maxsize=256)  # pure while _MD and its config never change at runtime; a lesson reloads on every exercise click
def markdown_to_html(text: str) -> str:
    protected, math = _protect(text)
    body = _MD.reset().convert(protected)
    for i, (display, tex) in enumerate(math):
        tex = html.escape(tex, quote=False)
        rep = f'<div class="math display">\\[{tex}\\]</div>' if display else f'<span class="math inline">\\({tex}\\)</span>'
        body = body.replace(f"<p>LUMENMATH{i}X</p>", rep) if display else body
        body = body.replace(f"LUMENMATH{i}X", rep)
    return body


_MD = markdown.Markdown(extensions=_MD_EXTENSIONS, extension_configs=_MD_CONFIG)  # built once; reset() per page
_PYGMENTS_CSS = HtmlFormatter(style="friendly").get_style_defs(".highlight")


def page(body_html: str, title: str = "", header_html: str = "", compact: bool = False) -> str:
    """Wrap rendered HTML in a full page (compact: less empty space, for the small quiz and card boxes). Asset URLs are relative to the assets folder (set as base URL)."""
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<link rel="stylesheet" href="katex/katex.min.css">
<link rel="stylesheet" href="lumen.css">
<style>{_PYGMENTS_CSS}</style>
<script defer src="katex/katex.min.js"></script>
<script defer src="katex/contrib/auto-render.min.js"></script>
</head><body{' class="compact"' if compact else ""}><article>
{header_html}
{body_html}
</article>
<script>
document.addEventListener("DOMContentLoaded", function () {{
  if (window.renderMathInElement) renderMathInElement(document.body, {{
    delimiters: [{{left: "\\\\[", right: "\\\\]", display: true}}, {{left: "\\\\(", right: "\\\\)", display: false}}],
    throwOnError: false}});
}});
</script>
</body></html>"""
