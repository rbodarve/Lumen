---
id: w04-03-filter-search-sort
title: "Boolean filtering, searching and sorting"
week: 4
order: 3
minutes: 40
objectives:
  - build boolean masks and combine them with &, | and ~
  - select with masks and integer lists, and count with mask.sum()
  - find positions with np.where and insertion points with np.searchsorted
  - sort values with np.sort and get the sorting order with argsort
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/numpy/filter.ipynb (boolean filter arrays)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/search.ipynb (where, searchsorted)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/sort.ipynb (sorting numbers, strings, 2-D)"}
verified: false
---
# Boolean filtering, searching and sorting

Data cleaning is mostly *selecting*: drop the outliers, keep one class, find the worst predictions. In NumPy you do it
with **masks**, not loops. pandas uses the same idea, so `df[df["age"] > 30]` from week 3 is a mask too.

## Masks

A comparison on an array gives a **boolean array** of the same shape:

```python
import numpy as np

x = np.array([3, 8, 1, 9, 4])
mask = x > 3          # [False  True False  True  True]
x[mask]               # [8 9 4]      keep where True (always a copy, always 1-D)
x[x % 2 == 0]         # [8 4]
mask.sum()            # 3            True counts as 1: "how many?"
mask.mean()           # 0.6          "what fraction?", e.g. accuracy = (pred == y).mean()
mask.any(), mask.all()
```

Combine masks with `&` (and), `|` (or) and `~` (not). Each comparison **needs parentheses**, because `&` binds
more tightly than `>`:

```python
x[(x > 2) & (x < 9)]    # [3 8 4]
x[(x < 2) | (x > 8)]    # [1 9]
x[~(x > 3)]             # [3 1]
x[x > 2 and x < 9]      # ValueError: truth value of an array is ambiguous
```

Python's `and`/`or` want **one** True or False. An array holds many, so NumPy refuses to guess.

Masks can also **assign**: `x[x < 0] = 0` sets every negative value to 0 in place (a ReLU, in one line).

## Fancy indexing with integer lists

An integer list or array picks positions in any order, and repeats are allowed:

```python
x[[0, 2, 2]]          # [3 1 1]
m = np.arange(12).reshape(3, 4)
m[[0, 2]]             # rows 0 and 2
```

Like masks, this always returns a **copy**.

## Searching

`np.where(condition)` returns the **indices** where the condition is true. For a 1-D array it returns a tuple with one array:

```python
np.where(x > 3)        # (array([1, 3, 4]),)
np.where(x > 3)[0]     # array([1, 3, 4])
```

With three arguments it is a vectorised if/else: `np.where(x > 3, x, 0)` gives `[0 8 0 9 4]`.

`np.searchsorted(sorted_a, v)` uses binary search on a **sorted** array. It returns the index where `v` would be
inserted to keep the order:

```python
s = np.array([10, 20, 30, 40])
np.searchsorted(s, 25)                 # 2
np.searchsorted(s, 20)                 # 1   (left side: before the equal value)
np.searchsorted(s, 20, side="right")   # 2
np.searchsorted(s, [5, 35])            # [0 3]
```

It takes $O(\log n)$ time. It is the tool for binning: "which price band does each value fall into?"

## Sorting

```python
np.sort(x)             # [1 3 4 8 9]   returns a sorted copy
np.sort(x)[::-1]       # descending
np.argsort(x)          # [2 0 4 1 3]   the indices that would sort x
np.sort(np.array(["banana", "apple", "cherry"]))   # alphabetical
np.sort(m, axis=1)     # sorts each row (axis=1 is the default for 2-D)
x.sort()               # sorts x in place, returns None
```

`argsort` is the more useful one. Use it to sort one array **by another**, or to find the top k:

```python
scores = np.array([0.2, 0.9, 0.5, 0.7])
names = np.array(["a", "b", "c", "d"])
order = np.argsort(scores)[::-1]       # highest first: [1 3 2 0]
names[order[:2]]                       # ['b' 'd']   the top 2
```

## Summary

- A comparison gives a mask. `x[mask]` filters; `mask.sum()` counts; `mask.mean()` gives a fraction.
- Combine masks with `&`, `|`, `~` and parentheses, never `and`/`or`.
- Mask and integer-list indexing return copies. Assigning through a mask edits in place.
- `np.where` finds indices or does an element-wise if/else. `searchsorted` does a binary search on sorted data.
- `np.sort` returns sorted values; `argsort` returns the order, which you can apply to other arrays.
