---
id: w03-05-python-for-java
title: "Python for Java programmers: the essentials for machine learning"
week: 3
order: 5
minutes: 45
objectives:
  - "map Java habits to Python: dynamic types, indentation, no semicolons, no main class"
  - use lists, dictionaries, comprehensions, f-strings and functions with default arguments
  - write a small class with __init__ and a dataclass
  - read files with with-blocks, handle exceptions, and test with assert/pytest
sources:
  - {id: nu-ccmaclrl, scope: "Course Materials (CCMACLRL-main)/0 - Basic Python, Pandas, matplotlib/Cheat Sheets: All.pdf, lists.pdf, Dictionaries.pdf, if_while.pdf, functions.pdf, Classes.pdf, files_exceptions.pdf, Testing.pdf"}
verified: false
---
# Python for Java programmers: the essentials for machine learning

The Machine Learning subject is taught in Python. You already think in variables, loops, methods and
classes from two terms of Java. This lesson maps that knowledge onto Python, so you can spend the ML weeks
on ML instead of syntax. The course's cheat sheets are a good one-page reference to keep open.

## The big differences at a glance

| Java | Python |
|---|---|
| `int n = 5;` (static types) | `n = 5` (dynamic types; optional hints: `n: int = 5`) |
| `{ }` blocks, `;` line ends | indentation (4 spaces) is the block, no semicolons |
| `public static void main` inside a class | code runs top to bottom; `if __name__ == "__main__":` for a script's entry point |
| `ArrayList<Integer>` | `list`: `[1, 2, 3]`, holds anything |
| `HashMap<String, Integer>` | `dict`: `{"ana": 90}` |
| `for (int i = 0; i < n; i++)` | `for i in range(n):` |
| `x == null` | `x is None` |
| `&&`, `||`, `!` | `and`, `or`, `not` |
| `s.equals(t)` | `s == t` (compares values); `is` compares identity |

Python ints never overflow: `2 ** 100` just works. `/` always gives a float (`7 / 2 == 3.5`), and `//`
is integer division (`7 // 2 == 3`).

## Lists, dicts and comprehensions

```python
scores = [88, 92, 75]
scores.append(95)              # like ArrayList.add
scores[-1]                     # 95: negative indexes count from the end
scores[1:3]                    # [92, 75]: a slice, from 1 up to (not incl.) 3
len(scores), sum(scores), max(scores)

grades = {"ana": 92, "ben": 75}
grades["cy"] = 88              # add or replace
grades.get("dee", 0)           # 0 if missing, instead of a KeyError
for name, g in grades.items():
    print(f"{name}: {g}")      # f-string: {expression} is replaced by its value

passed = [s for s in scores if s >= 80]          # list comprehension: map + filter in one line
squares = {n: n * n for n in range(4)}           # dict comprehension: {0: 0, 1: 1, 2: 4, 3: 9}
```

## Functions

```python
def mean(xs: list[float], default: float = 0.0) -> float:
    """Return the average of xs, or default for an empty list."""
    return sum(xs) / len(xs) if xs else default

mean([1, 2, 3])            # 2.0
mean([], default=-1)       # -1: arguments can be passed by name
```

Type hints (`list[float]`, `-> float`) are **not** checked when the code runs. They document the code and
let tools such as your editor or `mypy` catch mistakes.

## Classes

```python
class Account:
    def __init__(self, owner: str, balance: float = 0.0):   # the constructor; self = Java's this
        self.owner = owner
        self._balance = balance           # leading _ means "private by convention"

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    @property
    def balance(self) -> float:           # read like a field: acct.balance
        return self._balance
```

For plain data, `@dataclass` plays the role of a Java record:

```python
from dataclasses import dataclass

@dataclass(frozen=True)       # frozen = immutable, like a record
class Point:
    x: float
    y: float
```

## Files and exceptions

```python
from pathlib import Path

try:
    with open("scores.txt", encoding="utf-8") as f:   # 'with' = try-with-resources: closes the file
        numbers = [int(line) for line in f if line.strip()]
except FileNotFoundError:
    numbers = []
except ValueError as e:
    print(f"bad line: {e}")
    raise                                              # re-throw after logging

Path("out.txt").write_text("done\n", encoding="utf-8")
```

Python has no checked exceptions: nothing forces you to catch or declare them.

## Testing

```python
def test_mean():
    assert mean([2, 4]) == 3
    assert mean([], default=0) == 0
```

Save this in `test_something.py` and run `pytest`. Every function named `test_*` runs, and a failing
`assert` shows both values. That is less ceremony than JUnit.

## Summary

- Indentation is syntax. Types are dynamic, with optional hints. `/` is float division, `//` integer division.
- Lists, dicts, slices, comprehensions and f-strings do most everyday work.
- Classes use `__init__` and `self`. `@dataclass(frozen=True)` is Python's record.
- `with open(...)` closes files. Exceptions are unchecked. `pytest` runs plain `assert` tests.
