---
id: w02-03-files-exceptions
title: "Files and exceptions"
week: 2
order: 3
minutes: 45
objectives:
  - read and write text files safely with `with open(...)`
  - work with paths using pathlib
  - save and load structured data as JSON
  - handle errors with try / except / else / finally, and raise your own
sources:
  - {id: think-python-3e, scope: "Chapter 13 Files and Databases (13.1 paths, 13.5 storing data structures, 13.7 walking directories); 8.6 Writing files"}
  - {id: python-tutorial-312, scope: "Section 7.2 Reading and Writing Files", page: 63}
  - {id: python-tutorial-312, scope: "Section 7.2.2 Saving structured data with json", page: 65}
  - {id: python-tutorial-312, scope: "Sections 8.3-8.5 Handling, raising and clean-up of exceptions", page: 68}
verified: true
---
# Files and exceptions

Until now, everything your programs knew vanished when they stopped. Files let data outlive the
program: datasets, configuration, results, logs. And since files are exactly where things go wrong
(a missing file, a bad line), this lesson also shows how to **handle errors** instead of crashing.

## Reading and writing text

The safe way to use a file is a `with` block. It closes the file automatically, even if an error happens:

```python
with open("notes.txt", "w", encoding="utf-8") as f:   # "w" = write (creates or overwrites)
    f.write("first line\n")
    f.write("second line\n")

with open("notes.txt", encoding="utf-8") as f:        # default mode "r" = read
    text = f.read()                                    # the whole file as one string

with open("notes.txt", encoding="utf-8") as f:
    for line in f:                                     # line by line: memory-friendly for big files
        print(line.rstrip("\n"))
```

| Mode | Meaning |
|---|---|
| `"r"` | read (the default); error if the file doesn't exist |
| `"w"` | write; **erases** existing content |
| `"a"` | append to the end |

Two habits that prevent pain:

- Always pass `encoding="utf-8"`, so accents and emoji read the same on every computer.
- `write` doesn't add line endings; you add `"\n"` yourself. When reading, lines still end with
  `"\n"`, which `.rstrip("\n")` or `.strip()` removes.

## Paths with pathlib

File locations are best handled with `pathlib`, which works the same on Linux and Windows:

```python
from pathlib import Path

data = Path("data")                  # a relative path (from where the program runs)
data.mkdir(exist_ok=True)            # make the folder if needed
report = data / "report.txt"         # join paths with /
report.write_text("done\n", encoding="utf-8")
report.read_text(encoding="utf-8")   # 'done\n'
report.exists(), report.name, report.suffix   # (True, 'report.txt', '.txt')
for p in data.glob("*.txt"):         # every .txt file in the folder
    print(p)
```

`Path.read_text()` and `write_text()` are handy shortcuts for small files.

## Structured data: JSON

Text files store strings. To save lists and dictionaries, use **JSON**, a text format that nearly every
language and tool understands (you'll see it constantly when working with LLM APIs):

```python
import json

settings = {"name": "Ada", "scores": [88, 95], "active": True}
with open("settings.json", "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2)       # write

with open("settings.json", encoding="utf-8") as f:
    loaded = json.load(f)                  # read back: a normal dict
loaded["scores"][1]                        # 95
```

`json.dumps(obj)` and `json.loads(text)` do the same with strings instead of files.

## Exceptions: handling errors

An error that happens while a program runs is an **exception**. Uncaught, it stops the program with a
traceback. `try` / `except` lets you **catch** it and respond:

```python
def read_number(text):
    try:
        return int(text)
    except ValueError:
        return None          # "abc" isn't a number: return None instead of crashing

read_number("42")    # 42
read_number("abc")   # None
```

The full form adds `else` and `finally`:

```python
def parse_age(text):
    try:
        age = int(text)                  # the only line that can fail
    except ValueError:
        print(f"{text!r} is not a number")
        return None
    else:
        print("parsed", age)             # runs only if the try block raised nothing
        return age
    finally:
        print("checked", repr(text))     # always runs, error or not
```

For files, put the `with` block inside the `try`. `with` closes the file even when an error happens:

```python
try:
    with open("config.json", encoding="utf-8") as f:
        config = json.load(f)
except FileNotFoundError:
    config = {}                          # no config yet: use the defaults
```

Rules of thumb:

- Catch **specific** exceptions (`ValueError`, `FileNotFoundError`, `KeyError`), never a bare `except:`.
  A bare except also hides typos and bugs you *want* to see.
- Keep the `try` block small: only the line that can legitimately fail.
- `except ValueError as e:` gives you the exception object, so `print(e)` shows its message.

## Raising exceptions

Your own functions can signal "this input makes no sense" by **raising** an exception with a clear message:

```python
def mean(values):
    if not values:
        raise ValueError("mean() of an empty list")
    return sum(values) / len(values)
```

Failing loudly with a good message is far better than quietly returning a wrong number.

## Summary

- `with open(path, mode, encoding="utf-8") as f:` then `f.read()`, `for line in f:`, or `f.write(...)`. Modes: `r`, `w`, `a`.
- `pathlib.Path`: join with `/`, `.exists()`, `.read_text()`, `.write_text()`, `.glob("*.txt")`.
- `json.dump`/`json.load` save and restore lists and dicts.
- `try` / `except SpecificError` / `else` / `finally`; `raise ValueError("clear message")` for bad input.

**Read next:** the Python Tutorial sections 7.2 and 8.3-8.5, and Think Python chapter 13 (13.1, 13.5, 13.7).
