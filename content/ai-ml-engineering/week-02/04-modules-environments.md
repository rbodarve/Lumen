---
id: w02-04-modules-environments
title: "Modules, packages and environments"
week: 2
order: 4
minutes: 40
objectives:
  - import from the standard library in its different forms
  - split your own code into modules and use the `if __name__ == "__main__":` guard
  - explain what an environment is and why each project should have one
  - install, list and record packages with conda and pip
sources:
  - {id: python-tutorial-312, scope: "Chapter 6 Modules (6.1-6.4 packages)", page: 49}
  - {id: python-tutorial-312, scope: "Chapter 12 Virtual Environments and Packages", page: 105}
  - {id: eyan-setting-up-python-project-for-automation, scope: "Whole post: project layout, tooling, automation"}
  - {id: think-python-3e, scope: "2.4 The import statement"}
verified: true
---
# Modules, packages and environments

As programs grow, one file becomes unmanageable. **Modules** let you split code into files and reuse
other people's code. **Environments** keep each project's installed packages separate, so installing
something for one project never breaks another.

## Importing

A **module** is simply a `.py` file. Python ships with hundreds of them (the **standard library**),
and `import` makes one available:

```python
import math
math.sqrt(16)            # 4.0: use the module name as a prefix

from math import pi, sqrt
sqrt(2) * pi             # import specific names, no prefix needed

import statistics as st
st.mean([1, 2, 3])       # import under a shorter alias

from datetime import date
date.today()
```

Prefer `import module` or `from module import name`. Avoid `from module import *`, which dumps
every name into your file and makes it unclear where anything came from.

Standard-library modules worth knowing now: `math`, `random`, `statistics`, `datetime`, `json`,
`pathlib`, `string`, `collections` (for `Counter`, a ready-made counting dictionary), `csv`, `re`
(regular expressions).

## Your own modules

Any `.py` file you write can be imported by another file in the same folder:

```python
# textutils.py
def tokenize(text):
    return text.lower().split()
```

```python
# report.py
from textutils import tokenize
print(tokenize("Hello World"))
```

### The `__main__` guard

When Python *runs* a file, it sets the variable `__name__` to `"__main__"`. When a file is
*imported*, `__name__` is the module's name instead. That lets one file be both a reusable module
and a runnable script:

```python
# textutils.py
def tokenize(text):
    return text.lower().split()

if __name__ == "__main__":        # only when run directly: python textutils.py
    print(tokenize("Quick self-test"))
```

Importing `textutils` gives you `tokenize` without running the self-test. Put demo code and command-line
behaviour behind this guard.

### Packages

A **package** is a folder of modules, imported with dots: `from lumen.study import sm2` means "module
`study` inside package `lumen`". This app is organised exactly that way (`src/lumen/...`).

## Environments: one per project

Installing a package puts it into an **environment**: a Python interpreter plus its installed
packages. If every project shared one environment, upgrading a package for project A could break
project B. So each project gets its own.

You already use conda environments: `datasci` for this course (and `ml` for your other work). The daily commands:

```bash
conda env list                      # which environments exist (* marks the active one)
conda activate datasci              # switch to it
python -c "import sys; print(sys.executable)"   # which Python am I running?
conda list | grep pandas            # is pandas installed, and which version?
pip install some-package            # install into the ACTIVE environment
conda deactivate
```

The golden rule: **check which environment is active before installing anything.** Most "I installed
it but Python can't find it" problems come from installing into one environment and running another.

Python's built-in alternative to conda is `venv` (`python -m venv .venv`, then
`source .venv/Scripts/activate` in Git Bash or `.venv\Scripts\Activate.ps1` in PowerShell; on Linux and macOS
the folder is `bin`, not `Scripts`).
It works the same way; the Python Tutorial's chapter 12 explains it.

### Recording what a project needs

So a project can be rebuilt later or on another machine, record its packages:

```bash
pip freeze > requirements.txt             # exact versions of the installed Python packages
pip install -r requirements.txt           # recreate them elsewhere
conda env export > environment.yml        # the whole conda environment
```

In a conda environment, use `pip list --format=freeze > requirements.txt` instead. There, `pip freeze` can write
lines like `packaging @ file:///...`, which point to a folder on the computer that built the package, so
installing from them fails.

Modern projects list their dependencies in `pyproject.toml`; Lumen's own `pyproject.toml` is a small example.

## A tidy project layout

Eugene Yan's post on setting up a Python project (core reading this week) argues for a predictable
layout plus automation. A minimal version you'll reuse all course:

```text
my-project/
  src/my_project/      your package (modules)
  tests/               pytest tests (lesson 6)
  pyproject.toml       name, version, dependencies
  README.md            what it is, how to run it
  .gitignore           what Git should ignore (lesson 6)
```

## Summary

- `import module`, `from module import name`, `import module as alias`; avoid `import *`.
- Your own `.py` files are modules; `if __name__ == "__main__":` separates script behaviour from reusable code.
- Packages are folders of modules, imported with dots.
- One environment per project; check the active one before `pip install`; record needs in `requirements.txt` / `environment.yml` / `pyproject.toml`.

**Read next:** Python Tutorial chapters 6 and 12, then Eugene Yan's project-setup post (core).
