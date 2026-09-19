---
id: w01-06-lists-dicts-errors
title: "Lists, dictionaries and reading errors"
week: 1
order: 6
minutes: 50
objectives:
  - store many values in a list, then index, slice, loop over and change it
  - look values up by key in a dictionary and count things with one
  - read a traceback from the bottom up and recognise the common error types
  - debug with a simple, repeatable routine
sources:
  - {id: python-tutorial-312, scope: "Section 3.1.3 Lists", page: 18}
  - {id: python-tutorial-312, scope: "Section 5.1 More on Lists", page: 39}
  - {id: python-tutorial-312, scope: "Section 5.5 Dictionaries", page: 45}
  - {id: python-tutorial-312, scope: "Chapter 8 Errors and Exceptions (8.1-8.3)", page: 67}
  - {id: think-python-3e, scope: "3.7 Tracebacks; the Debugging sections of chapters 1-3"}
verified: false
---
# Lists, dictionaries and reading errors

Programs rarely work with one value at a time. This lesson introduces Python's two workhorse
**collections**. Week 2 goes much deeper; here you learn enough to use them. The second half is about
the skill that saves the most time as a programmer: reading error messages calmly.

## Lists: ordered collections

A **list** holds values in order, inside square brackets:

```python
scores = [72, 88, 95, 60]
names = ["Ada", "Alan", "Grace"]
mixed = [1, "two", 3.0, True]    # allowed, though usually one type per list is clearer
empty = []
```

Lists use the same indexing and slicing as strings (indexes start at 0):

```python
scores[0]      # 72
scores[-1]     # 60
scores[1:3]    # [88, 95]
len(scores)    # 4
88 in scores   # True
```

Unlike strings, lists are **mutable**: you can change them in place.

```python
scores[3] = 65          # replace an item
scores.append(100)      # add to the end    -> [72, 88, 95, 65, 100]
scores.remove(72)       # remove a value    -> [88, 95, 65, 100]
scores.sort()           # sort in place     -> [65, 88, 95, 100]
```

Handy built-ins work on lists of numbers: `sum(scores)`, `min(scores)`, `max(scores)`, and
`sorted(scores)`, which returns a *new* sorted list and leaves the original alone.

Loops and lists go together, and the accumulator pattern from lesson 4 builds new lists:

```python
passed = []                  # start with an empty list
for s in scores:
    if s >= 70:
        passed.append(s)     # add matching items
print(passed)                # [88, 95, 100]
```

## Dictionaries: look things up by key

A **dictionary** (`dict`) stores **key: value** pairs. You look a value up by its key instead of
by position, like a word in a real dictionary:

```python
ages = {"Ada": 36, "Alan": 41}
ages["Ada"]            # 36
ages["Grace"] = 85     # add a new pair (or replace an existing one)
"Alan" in ages         # True: `in` checks the keys
ages.get("Bob", 0)     # 0: .get returns a default instead of crashing if the key is missing
len(ages)              # 3
```

Loop over the pairs with `.items()`:

```python
for name, age in ages.items():
    print(f"{name} is {age}")
```

**Counting with a dictionary** is one of the most common patterns in data work:

```python
counts = {}
for word in "the cat and the hat".split():
    counts[word] = counts.get(word, 0) + 1
print(counts)   # {'the': 2, 'cat': 1, 'and': 1, 'hat': 1}
```

Keys must be unique and unchangeable (strings and numbers are typical); values can be anything.

## Reading errors (tracebacks)

When something goes wrong, Python prints a **traceback**:

```text
Traceback (most recent call last):
  File "report.py", line 7, in <module>
    print(average(scores))
  File "report.py", line 3, in average
    return total / len(values)
ZeroDivisionError: division by zero
```

Read it **from the bottom up**:

1. **Last line:** the error type and message (`ZeroDivisionError: division by zero`).
2. **The line just above:** the exact code that failed (`return total / len(values)`), with its file and line number.
3. **Further up:** how the program got there. `average` was called from line 7. The bug is often
   in the caller: here, `scores` was an empty list.

### The errors you'll meet most

| Error | Usually means |
|---|---|
| `SyntaxError` | Not valid Python: missing `:`, bracket or quote, or `=` instead of `==` |
| `IndentationError` | Inconsistent indentation of a block |
| `NameError` | A misspelled or not-yet-defined name |
| `TypeError` | An operation on the wrong type (`"a" + 1`), or wrong number of arguments |
| `ValueError` | Right type, bad value: `int("abc")` |
| `IndexError` | List/string position that doesn't exist: `[1, 2][5]` |
| `KeyError` | Dictionary key that doesn't exist: `ages["Zoe"]` |
| `ZeroDivisionError` | Dividing by zero |

## A debugging routine

When your code doesn't work, follow the same calm steps every time:

1. **Read the whole error**, bottom up. Most messages tell you exactly what's wrong.
2. **Reproduce it** with the smallest input that fails.
3. **Look at the values**: add `print(repr(x))` just before the failing line. `repr` shows quotes
   and hidden spaces, so `'42 '` vs `42` becomes obvious.
4. **Change one thing, run again.** If it's still wrong, undo and try the next idea.
5. **Explain the code out loud**, line by line ("rubber duck debugging"). Saying what each line
   *should* do often reveals where it doesn't.

A special class of bug is the **off-by-one error**: a loop or index that is one too many or one too few.
The last item of a list of length `n` is at index `n - 1`, not `n`, and `range(n)` stops before `n`.
Exercise 3 below is one.

## Summary

- Lists: `[a, b, c]`, index from 0, slice, `len`, `in`, and change them with `append`, `remove`, `sort`.
- Dicts: `{key: value}`, look up with `d[key]` or `d.get(key, default)`, loop with `.items()`, count with `d.get(k, 0) + 1`.
- Tracebacks: read bottom up. The error type, then the failing line, then how you got there.
- Debug with small steps: reproduce, inspect with `print(repr(x))`, change one thing at a time.

**Read next:** the Python Tutorial's Lists (3.1.3), More on Lists (5.1), Dictionaries (5.5) and
Errors and Exceptions (8.1-8.3). Week 2 covers lists and dictionaries in depth.
