---
id: w02-01-lists-tuples
title: "Lists in depth, tuples and looping tools"
week: 2
order: 1
minutes: 45
objectives:
  - explain aliasing, and copy a list when you need an independent one
  - write list comprehensions for transform-and-filter jobs
  - use tuples, tuple unpacking and functions that return several values
  - loop with enumerate, zip and sorted(..., key=...)
sources:
  - {id: think-python-3e, scope: "Chapter 9 Lists (9.5-9.11, especially 9.10 Aliasing) and Chapter 11 Tuples (11.1-11.7)"}
  - {id: python-tutorial-312, scope: "Section 5.1 More on Lists", page: 39}
  - {id: python-tutorial-312, scope: "Section 5.1.3 List Comprehensions", page: 41}
  - {id: python-tutorial-312, scope: "Section 5.3 Tuples and Sequences", page: 44}
  - {id: python-tutorial-312, scope: "Section 5.6 Looping Techniques", page: 46}
verified: false
---
# Lists in depth, tuples and looping tools

Last week you met lists. This lesson covers the parts that trip people up, like two names for the same
list, and the tools that make loops short and clear.

## Two names, one list: aliasing

Assignment never copies a list. It gives the **same** list a second name:

```python
a = [1, 2, 3]
b = a          # b and a refer to the same list object
b.append(4)
print(a)       # [1, 2, 3, 4]: changing it through b changed "a" too
```

This is called **aliasing**. It also happens when you pass a list into a function: the function works
on *your* list, not a copy. That's useful when you mean it and a nasty surprise when you don't.

When you need an independent list, **copy** it:

```python
c = a.copy()   # or list(a), or a[:]
c.append(5)
print(a)       # [1, 2, 3, 4]: unchanged
```

`is` tells you whether two names refer to the same object; `==` whether the contents are equal:
`a == c[:4]` is `True`, `a is b` is `True`, `a is c` is `False`.

Strings and numbers don't have this problem because they can't be changed in place.

## List comprehensions

Many loops follow the pattern "make a new list by transforming and/or filtering an old one".
A **list comprehension** writes that in one line:

```python
nums = [3, 8, 1, 6]

squares = [n * n for n in nums]              # transform: [9, 64, 1, 36]
big = [n for n in nums if n > 4]             # filter:    [8, 6]
big_squares = [n * n for n in nums if n > 4] # both:      [64, 36]
```

Read it as "**`n * n` for each `n` in `nums`, keeping only those where `n > 4`**". It's equivalent to
the accumulator loop from week 1, just shorter. If a comprehension needs more than one condition or
gets hard to read, go back to a normal loop. Clarity wins.

## Tuples

A **tuple** is like a list that can't be changed, written with parentheses (or just commas):

```python
point = (3, 4)
rgb = 255, 128, 0        # parentheses are optional
point[0]                 # 3: indexing and slicing work
point[0] = 9             # TypeError: tuples are immutable
```

Use tuples for small, fixed groups of values that belong together: a coordinate, an (x, y) pair, a
record from a file. Because they can't change, tuples can be dictionary keys; lists can't.

### Unpacking

Python can assign the parts of a tuple (or list) to several names at once:

```python
x, y = point             # x = 3, y = 4
a, b = b, a              # swap two variables without a temporary one
```

So a function can **return several values** by returning a tuple:

```python
def min_max(values):
    return min(values), max(values)

lo, hi = min_max([4, 9, 1])   # lo = 1, hi = 9
```

## Looping tools

**`enumerate`** gives you the position and the item together, so you don't manage a counter yourself:

```python
for i, name in enumerate(["Ada", "Alan", "Grace"], start=1):
    print(i, name)       # 1 Ada / 2 Alan / 3 Grace
```

**`zip`** walks through several sequences side by side, pairing their items:

```python
names = ["Ada", "Alan"]
scores = [92, 85]
for name, score in zip(names, scores):
    print(f"{name}: {score}")
```

`zip` stops at the shortest sequence, so mismatched lengths silently drop items.

**`sorted` with `key`** sorts by any rule you give it as a function:

```python
words = ["banana", "Kiwi", "apple"]
sorted(words)                    # ['Kiwi', 'apple', 'banana']: capitals first
sorted(words, key=str.lower)     # ['apple', 'banana', 'Kiwi']: ignore case
sorted(words, key=len)           # ['Kiwi', 'apple', 'banana']: shortest first

people = [("Ada", 36), ("Alan", 41), ("Grace", 30)]
sorted(people, key=lambda p: p[1])   # sort by age
```

`lambda p: p[1]` is a tiny unnamed function: "given `p`, return `p[1]`". Add `reverse=True` for
largest first.

## Summary

- Assigning or passing a list shares it (aliasing); use `.copy()` for an independent list. `is` checks identity, `==` contents.
- List comprehensions: `[expr for x in items if condition]`.
- Tuples are immutable sequences; unpacking (`x, y = pair`) lets functions return several values.
- `enumerate` for position and item, `zip` to pair sequences, `sorted(items, key=...)` to sort by any rule.

**Read next:** Think Python chapters 9 and 11, and the Python Tutorial sections 5.1, 5.3 and 5.6.
