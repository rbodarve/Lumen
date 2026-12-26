import re

from lumen.render import markdown_to_html, page


def test_inline_and_display_math_become_katex_delimiters():
    out = markdown_to_html("Area is $\\pi r^2$.\n\n$$\\sum_{i=1}^n x_i$$\n")
    assert '<span class="math inline">\\(\\pi r^2\\)</span>' in out
    assert '<div class="math display">\\[\\sum_{i=1}^n x_i\\]</div>' in out


def test_markdown_does_not_mangle_math_underscores():
    out = markdown_to_html("$a_1 + b_2$ and $x_i y_i$")
    assert "<em>" not in out and "a_1 + b_2" in out


def test_dollars_in_code_are_not_math():
    out = markdown_to_html("Use `$HOME` here.\n\n```bash\necho $PATH $USER\n```\n")
    assert "math" not in out
    assert "$HOME" in out and "$PATH" in out


def test_prices_are_not_math():
    assert "math" not in markdown_to_html("It costs $5 and $10 later.")


def test_code_is_highlighted():
    out = markdown_to_html("```python\ndef f(x):\n    return x\n```\n")
    assert 'class="highlight"' in out


def test_page_references_only_local_assets():
    html = page(markdown_to_html("# Title\n\n![img](https://example.com/x.png)"), title="T")
    # the page itself must not pull in remote CSS/JS/fonts (remote images in lessons are blocked by offline.py)
    for tag in re.findall(r"<(?:script|link)[^>]+>", html):
        assert "http" not in tag, tag


def test_list_directly_under_a_paragraph_becomes_a_list():
    assert markdown_to_html("Three kinds:\n- a\n- b").count("<li>") == 2
    assert markdown_to_html("Steps:\n1. a\n2. b").count("<li>") == 2


def test_wrapped_sentences_and_existing_lists_stay_as_they_are():
    assert "<li>" not in markdown_to_html("They don't add up to\n1. Divide each by the sum.")
    assert "<p>" not in markdown_to_html("- a\n  more\n- b\n    - c")  # no blank line inside: the list stays tight
    assert "<li>" not in markdown_to_html("```text\nx\n- y\n```")


def test_long_code_tables_and_math_do_not_scroll_the_page_sideways(app):
    from lumen.ui.common import show_html, web_view
    from qt_helpers import wait_for
    long_path = "C:\\Users\\someone\\projects\\python\\lumen\\work\\week-01\\w01-01-programs-and-chatbots__e1.py"
    md = (f"Your file: `{long_path}`\n\n- see {long_path.replace(chr(92), '/')}\n\n| Resource | Part |\n|---|---|\n| A | {'Course Materials/' * 3 + 'x' * 60} |\n\n"
          "$$" + " + ".join(f"a_{{{i}}} x_{{{i}}}" for i in range(40)) + "$$\n")
    view = web_view()
    view.resize(500, 400)
    view.show()
    done = []
    view.loadFinished.connect(done.append)
    show_html(view, page(markdown_to_html(md), title="t"))
    assert wait_for(lambda: done)
    wait_for(lambda: False, 300)  # KaTeX renders after load
    box = {}
    view.page().runJavaScript("document.documentElement.scrollWidth - document.documentElement.clientWidth", 0,
                              lambda r: box.setdefault("r", r))
    assert wait_for(lambda: "r" in box)
    assert box["r"] <= 1, f"page scrolls sideways by {box['r']}px"
    view.close()
