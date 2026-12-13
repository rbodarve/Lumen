---
id: w02-01-files-and-your-own-data
title: "Files: loading your own data"
week: 2
order: 1
minutes: 40
objectives:
  - open, read and close a text file with a with block
  - give the right path and encoding, and explain a FileNotFoundError
  - split a file into lines or entries and loop over them
  - write results to a new file without destroying the input
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 3: Using files in Python; Loading and using your own data; Reading journals from food critics"}
  - {id: python-tutorial-312, scope: "Section 7.2 Reading and Writing Files", page: 63}
  - {id: python-tutorial-312, scope: "Section 5.1.3 List Comprehensions", page: 41}
  - {id: think-python-3e, scope: "13.1 Filenames and paths"}
verified: false
---
# Files: loading your own data

So far every value was typed into the program. Module 3 of the course brings in **your own data**: journal entries, lists of places,
anything saved in a file. A program that reads files can work on a thousand entries as easily as on one.

## Reading a whole file

```python
with open("journal.txt", encoding="utf-8") as f:
    text = f.read()

print(len(text))   # number of characters
```

`open` connects to the file and gives a file object, here named `f`. `f.read()` returns the whole file as **one string**. The
`with` block closes the file automatically when its indented body ends, even if an error happens inside it. Always use `with` for
files.

`encoding="utf-8"` tells Python how the bytes on disk turn into characters. Without it, Python uses the system default, which on
Windows can garble or reject characters such as ñ, é or emoji. Name it every time.

## Where is the file? Paths

`"journal.txt"` is a **relative path**: Python looks for it in the **current working directory**, the folder the program runs from.
In the course's notebooks that is the notebook's folder. When you run a script from another folder, the same line fails:

```
FileNotFoundError: [Errno 2] No such file or directory: 'journal.txt'
```

Fixes: run from the right folder, or give a path such as `"data/journal.txt"`. `pathlib` makes paths that work on Windows and Linux
alike:

```python
from pathlib import Path
path = Path("data") / "journal.txt"
text = path.read_text(encoding="utf-8")   # open, read and close in one call
```

## Line by line

```python
with open("places.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

Looping over a file gives one line at a time, **including** its line break, `"\n"`, at the end. `strip()` removes it, along with
stray spaces. `text.splitlines()` gives a list of lines without the breaks.

Files often separate **entries** with a blank line. Split on two line breaks:

```python
entries = [e.strip() for e in text.split("\n\n") if e.strip()]
```

The `if e.strip()` part drops empty pieces, for example from extra blank lines at the end. (This one-line loop is a **list
comprehension**: the same as an empty list, a for loop and `append`, written in one line.)

## Writing a file

```python
with open("summary.txt", "w", encoding="utf-8") as f:
    f.write("Restaurants found: 3\n")
```

The second argument is the **mode**: `"r"` read (the default), `"w"` write, `"a"` append. **`"w"` empties the file first, without
asking.** Opening your input file with `"w"` by mistake erases it. Write results to a new file name, and keep the originals in a
folder you only read from.

`write` does not add a line break; add `"\n"` yourself.

## Files and language models

In the course, the text of each journal entry goes into a prompt: "Here is a food critic's journal entry: ... List the restaurants
mentioned." Two practical limits:

- A model reads a limited amount of text per request (its **context window**), and you pay per token. Send one entry at a time, not
  the whole folder in one prompt.
- What you send leaves your computer. Do not send private files to an online model unless you are allowed to.

> **Takeaway:** read files in a `with` block, with `encoding="utf-8"`. Relative paths depend on the folder you run from. Loop over
> lines and `strip()` them; split entries on blank lines. Mode `"w"` wipes a file, so write results to a new one.
