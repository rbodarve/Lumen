---
id: w01-01-first-steps
title: "First steps: running Python, values and types"
week: 1
order: 1
minutes: 40
objectives:
  - run Python interactively and from a file in the datasci environment
  - use Python as a calculator with + - * / // % and **
  - tell apart the main value types (int, float, str, bool) and convert between them
  - read the last line of an error message
sources:
  - {id: think-python-3e, scope: "Chapter 1 (1.1-1.5 arithmetic, expressions, strings, values and types)"}
  - {id: python-tutorial-312, scope: "Section 3.1.1 Numbers", page: 13}
verified: true
---
# First steps: running Python, values and types

A program is a list of instructions that a computer follows exactly. Python is a language for writing
those instructions that reads almost like English. Before writing programs, let's get comfortable
asking Python small questions and reading its answers.

## Two ways to run Python

**1. Interactively (the REPL).** In a terminal (PowerShell or Git Bash):

```bash
conda activate datasci
python
```

You'll see a `>>>` prompt. Type an expression, press Enter, and Python answers immediately.
This is the fastest way to try an idea. Leave with `exit()` or Ctrl+D.

**2. From a file (a script).** Save instructions in a file ending in `.py`, for example `hello.py`:

```python
print("Hello, Python!")
print(2 + 3)
```

and run it with `python hello.py`. Scripts are how real programs are written, and how your
auto-checked exercises in Lumen work: you edit a file, and Lumen runs it.

!!! note "One difference to remember"
    In the REPL, typing `2 + 3` shows `5` automatically. In a script, nothing appears unless you
    `print()` it. If a script "does nothing", check whether you forgot `print`.

## Python as a calculator

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `+` `-` | add, subtract | `7 - 10` | `-3` |
| `*` | multiply | `6 * 7` | `42` |
| `/` | divide (always gives a decimal) | `7 / 2` | `3.5` |
| `//` | floor division: divide, round **down** | `7 // 2` | `3` |
| `%` | remainder ("modulo") | `7 % 2` | `1` |
| `**` | power | `2 ** 10` | `1024` |

`//` and `%` belong together. Sharing 7 slices among 2 people gives `7 // 2 == 3` each and
`7 % 2 == 1` left over. You'll use `%` constantly, for example `n % 2 == 0` means "n is even".

**Order of operations** is the one from school: `**` first, then `* / // %`, then `+ -`.
Use parentheses whenever you're unsure. They cost nothing and make intent clear:

```python
print(2 + 3 * 4)     # 14
print((2 + 3) * 4)   # 20
print(-2 ** 2)       # -4, because ** happens before the minus sign
```

## Values have types

Every value in Python has a **type**, which decides what you can do with it. Ask with `type()`:

```python
print(type(42))       # <class 'int'>    whole number
print(type(3.5))      # <class 'float'>  number with a decimal point
print(type("42"))     # <class 'str'>    text (a "string"), always in quotes
print(type(True))     # <class 'bool'>   True or False
```

`42` and `"42"` look alike but are completely different: one is a number, the other is two
characters of text. `42 + 1` is `43`, while `"42" + "1"` is `"421"` (text gets joined), and
`"42" + 1` is an error.

**Converting** between types uses the type's name like a function:

```python
int("42")      # 42      text -> whole number
float("3.5")   # 3.5     text -> decimal
str(42)        # '42'    number -> text
int(3.99)      # 3       float -> int chops off the decimals (it does NOT round)
round(3.99)    # 4       use round() to round
```

!!! note "Why 0.1 + 0.2 isn't exactly 0.3"
    Try `0.1 + 0.2`. You get `0.30000000000000004`. Computers store decimals in binary, and most
    decimals can't be stored exactly, so tiny errors appear. It's normal, not a bug in your code.
    Compare decimals with a tolerance, or round when you display them.

## Comments

Anything after `#` on a line is a **comment**. Python ignores it; humans read it.
Use comments to say *why*, not *what*:

```python
seconds = 7 * 24 * 60 * 60   # days x hours x minutes x seconds in one week
```

## Your first error messages

Mistakes are normal and Python tells you what went wrong. Read the **last line first**:

```text
>>> print "hi"
SyntaxError: Missing parentheses in call to 'print'. Did you mean print(...)?
>>> prnt("hi")
NameError: name 'prnt' is not defined. Did you mean: 'print'?
>>> "age: " + 30
TypeError: can only concatenate str (not "int") to str
```

- `SyntaxError`: the code isn't valid Python (typo, missing bracket or quote).
- `NameError`: you used a name Python doesn't know (often a spelling mistake).
- `TypeError`: you combined values of types that don't fit together.

!!! note "The prompt changed to `...`"
    If you forget a closing bracket at the `>>>` prompt, Python doesn't complain. It shows `...` and
    waits for the rest. Type the missing `)` and press Enter, or press Ctrl+C to start over. In a file,
    the same mistake gives `SyntaxError: '(' was never closed`.

Lesson 6 goes deeper into reading errors. For now: read the last line, then look at the line it points to.

## Summary

- Run Python interactively with `python` (in `datasci`) or run a file with `python file.py`.
- `/` always gives a decimal; `//` rounds down; `%` gives the remainder; `**` is power.
- Main types: `int`, `float`, `str`, `bool`. Convert with `int()`, `float()`, `str()`.
- Error messages: read the last line first.

**Read next:** Think Python chapter 1 (sections 1.1-1.5) and the Python Tutorial's "Numbers" section.
