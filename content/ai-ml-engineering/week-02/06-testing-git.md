---
id: w02-06-testing-git
title: "Testing with pytest, and Git basics"
week: 2
order: 6
minutes: 50
objectives:
  - write small automated tests with assert and run them with pytest
  - choose test cases, including edge cases, and test that errors are raised
  - explain Git's three areas (working directory, staging area, repository)
  - use the everyday Git commands and write useful commit messages
sources:
  - {id: think-python-3e, scope: "7.7 Doctest (testing inside docstrings)"}
  - {id: pro-git-2e, scope: "Ch. 1 Getting Started (What is Git?, First-Time Setup)", page: 20}
  - {id: pro-git-2e, scope: "Ch. 2 Git Basics (getting a repo, recording changes, history, undoing)", page: 32}
  - {id: pro-git-2e, scope: "Ch. 3.1-3.2 Branches in a nutshell, basic branching and merging", page: 69}
  - {id: eyan-setting-up-python-project-for-automation, scope: "Sections on testing and automation"}
verified: true
---
# Testing with pytest, and Git basics

Two habits separate hobby scripts from engineering: **automated tests**, which tell you the code still
works after every change, and **version control**, which records every change so you can see, explain
and undo it. Both are essential in AI engineering, where pipelines are long and "it worked yesterday" is a daily problem.

## Tests are code that checks code

You've already been on the receiving end: Lumen's *Run checks* button runs small pieces of code against
your functions. A **unit test** is exactly that, written by you, for your own code:

```python
# slug.py
def slugify(title):
    kept = "".join(ch for ch in title if ch.isalnum() or ch == " ")
    return "-".join(kept.lower().split())
```

```python
# test_slug.py
from slug import slugify

def test_basic():
    assert slugify("Hello World") == "hello-world"

def test_punctuation_is_removed():
    assert slugify("Hi, there!") == "hi-there"

def test_empty_title():
    assert slugify("") == ""
```

Run them from the project folder (in `datasci`, which has pytest):

```bash
pytest -q
...                      [100%]
3 passed in 0.01s
```

How pytest finds tests: files named `test_*.py`, functions named `test_*`. Each test is a plain
function with `assert` statements. If an assert is false, pytest reports the failure and shows the
values on both sides of the `==`, so the message usually tells you what's wrong.

### What to test

- **A normal case**: the example you'd show someone.
- **Edge cases**: empty input, one item, zero, negative numbers, very large values, unusual characters.
  Bugs cluster at the edges (remember the off-by-one errors from week 1).
- **Errors**: that bad input raises the right exception:

```python
import pytest
from stats import mean

def test_mean_of_empty_list_raises():
    with pytest.raises(ValueError):
        mean([])
```

- **Many similar cases at once** with `parametrize`:

```python
@pytest.mark.parametrize("title, slug", [
    ("Hello World", "hello-world"),
    ("  A  B ", "a-b"),
    ("Python 3.12", "python-312"),
])
def test_slugify_cases(title, slug):
    assert slugify(title) == slug
```

A good test fails when the code is wrong. A test that can never fail, such as an empty test, is worse than
no test, because it gives false confidence. Exercise 1 checks exactly that about *your* tests.

Some developers write the test *first*, watch it fail, then write the code until it passes
("test-driven development"). Even if you don't always do that, writing a test when you fix a bug stops
that bug from ever coming back.

## Git: version control

**Git** records snapshots of your project over time. Each snapshot is a **commit**: the state of your
files, plus who made it, when, and a message saying why. You can compare any two commits, go back to
an old one, and work on experiments without risking the working version. This app's own history is
in Git: every lesson you've read was saved as a separate commit.

### The three areas

1. **Working directory**: your files as they are now, where you edit.
2. **Staging area**: the changes you've chosen to include in the next commit (`git add`).
3. **Repository**: the saved history of commits (`git commit`).

Staging lets you commit related changes together and leave unfinished work out.

### Everyday commands

```bash
git config --global user.name "Your Name"          # once per computer
git config --global user.email "you@example.com"

git init -b main             # start tracking the current folder (creates .git/); the first branch is called main
git status                   # what changed? what's staged? (run this constantly)
git add slug.py test_slug.py # stage specific files
git commit -m "Add slugify with tests"
git log --oneline            # history, one line per commit
git diff                     # unstaged changes, line by line
git diff --staged            # what will go into the next commit
git restore slug.py          # throw away uncommitted edits to a file (careful!)
```

### Good commit messages

A commit message explains **why**, in the imperative mood: "Fix off-by-one in last_item", not
"changes" or "stuff". Commit small, related changes often. Each commit should leave the project working.

### .gitignore

Some files should never be committed: data files, secrets like API keys, environment folders, caches.
List patterns in a `.gitignore` file:

```text
__pycache__/
.venv/
data/
*.log
.env
```

Once a secret is committed, it stays in the history even if you delete the file later, so ignore
secrets from the start. (Lumen's `.gitignore` keeps your library, private copies and personal data
out of its repository for the same reason.)

### Branches, briefly

A **branch** is a separate line of work. Make one to try something without disturbing `main`:

```bash
git switch -c try-new-idea    # create a branch and move to it
# ...edit, add, commit...
git switch main               # back to the working version
git merge try-new-idea        # bring the experiment in once it works
```

Remotes such as GitHub (`git push`, `git pull`) share repositories between computers and people; Pro Git
chapter 2.5 covers them. For this course, local Git is enough.

## Summary

- Tests: `test_*.py` files with `test_*` functions using `assert`; run `pytest -q`. Cover normal cases, edge cases and errors (`pytest.raises`); use `parametrize` for many cases.
- A useful test fails when the code is wrong.
- Git: edit (working directory), `git add` (staging), `git commit -m "why"` (history); check with `git status`, `git log --oneline`, `git diff`.
- `.gitignore` keeps data, secrets and caches out; branches let you experiment safely.

**Read next:** Pro Git chapters 1-2 and 3.1-3.2 (use the "open p." links above), and the testing part of
Eugene Yan's project-setup post.
