---
id: w03-01-numpy-arrays
title: "NumPy arrays and vectorized computing"
week: 3
order: 1
minutes: 45
objectives:
  - create NumPy arrays and inspect their shape, size and dtype
  - index and slice 1-D and 2-D arrays, including whole rows and columns
  - replace Python loops with vectorized operations and universal functions
  - reshape arrays and understand what an axis is
sources:
  - {id: python-data-science-handbook, scope: "Notebooks 2.01-2.03: data types, basics of NumPy arrays, ufuncs"}
  - {id: yt-3b1b-essence-linear-algebra, scope: "Chapter 1: Vectors (the list-of-numbers view)"}
verified: true
---
# NumPy arrays and vectorized computing

Python lists are flexible, but slow for number crunching: every item is a separate Python object, and
every loop step goes through the interpreter. **NumPy** stores numbers in one compact block of memory and
runs operations on the whole block in fast compiled code. Almost every data and ML library, including pandas,
scikit-learn and PyTorch, is built on NumPy's ideas, so it's the most important library in this course.

```python
import numpy as np      # the universal convention
```

## Creating arrays

```python
a = np.array([3, 1, 4, 1, 5])           # from a list
m = np.array([[1, 2, 3], [4, 5, 6]])    # 2-D: a list of rows

np.zeros(4)            # [0. 0. 0. 0.]
np.ones((2, 3))        # 2 rows x 3 columns of 1.0
np.arange(0, 10, 2)    # [0 2 4 6 8]   like range, but an array
np.linspace(0, 1, 5)   # [0.   0.25 0.5  0.75 1.  ]   5 evenly spaced points, both ends included
rng = np.random.default_rng(seed=42)    # a random generator; the seed makes results repeatable
rng.normal(size=3)     # three random numbers from a bell curve
```

Every array has a few attributes you'll check constantly:

```python
m.shape    # (2, 3)   rows, columns
m.ndim     # 2        number of dimensions (axes)
m.size     # 6        total number of elements
m.dtype    # int64    the element type, the same for every element
```

Unlike a list, an array holds **one type**. Mixing an int and a float gives all floats, and `np.array([1, "a"])`
turns everything into text, which is rarely what you want.

## Indexing and slicing

1-D arrays index like lists. 2-D arrays take `[row, column]`:

```python
m = np.array([[1, 2, 3],
              [4, 5, 6]])
m[0, 2]      # 3        row 0, column 2
m[1]         # [4 5 6]  a whole row
m[:, 1]      # [2 5]    a whole column: ":" means "all rows"
m[:, 1:]     # [[2 3] [5 6]]   columns 1 onward
```

!!! note "Slices are views, not copies"
    Slicing an array doesn't copy the data; it's another window onto the same memory. Changing a slice
    changes the original. Use `.copy()` when you need independent data. This is aliasing again (week 2),
    and it's deliberate: it keeps NumPy fast.

## Vectorized operations

Arithmetic on arrays works **element by element**, with no loop needed:

```python
prices = np.array([10.0, 20.0, 30.0])
qty = np.array([3, 1, 2])

prices * qty          # [30. 20. 60.]
prices * 1.2          # [12. 24. 36.]    a number is applied to every element
prices ** 2           # [100. 400. 900.]
(prices * qty).sum()  # 110.0
```

Compare the Python-loop version:

```python
total = 0
for p, q in zip(prices, qty):
    total += p * q
```

Both give 110, but on a million elements the NumPy version is typically tens of times faster (about 40x on
this laptop; the exact factor depends on the machine and the operation), and it reads more like the maths. **Thinking in whole arrays instead of loops** is the key skill of this lesson.

**Universal functions** ("ufuncs") apply maths to every element: `np.sqrt`, `np.exp`, `np.log`,
`np.abs`, `np.sin`, `np.rint` (round to the nearest whole number). For example, `np.exp(np.array([0, 1]))` gives `[1. 2.71828183]`.

## Axes and reshaping

Many operations take an `axis` argument, which says **which direction to collapse**:

```python
m = np.array([[1, 2, 3],
              [4, 5, 6]])
m.sum()          # 21      everything
m.sum(axis=0)    # [5 7 9] collapse the rows: one result per column
m.sum(axis=1)    # [ 6 15] collapse the columns: one result per row
```

Remember it as: `axis=0` goes *down* the rows, `axis=1` goes *across* the columns.

`reshape` changes the shape without changing the data, as long as the total size stays the same:

```python
np.arange(6).reshape(2, 3)    # [[0 1 2] [3 4 5]]
np.arange(6).reshape(3, -1)   # -1 means "work it out": shape (3, 2)
m.T                           # the transpose: rows become columns, shape (3, 2)
m.ravel()                     # flatten back to 1-D: [1 2 3 4 5 6]
```

## Summary

- `np.array`, `np.zeros`, `np.ones`, `np.arange`, `np.linspace`, `rng.normal`; check `.shape`, `.ndim`, `.size`, `.dtype`.
- Index 2-D arrays with `[row, col]`; `:` means "all"; slices are views (use `.copy()`).
- Operations and ufuncs work element by element, with no loops; this is fast and reads like maths.
- `axis=0` collapses rows (per-column results), `axis=1` collapses columns (per-row); `reshape`, `.T`, `.ravel()` change shape.

**Read next:** the Python Data Science Handbook notebooks 2.01-2.03, then 3Blue1Brown's "Vectors" video
(online, or its transcript offline from the resource card).
