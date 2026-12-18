---
id: w04-02-indexing-slicing
title: "Indexing and slicing in n dimensions, copies and views"
week: 4
order: 2
minutes: 40
objectives:
  - index 1-D, 2-D and 3-D arrays, including with negative indices
  - slice with start:stop:step along each axis
  - tell a view from a copy and predict when changing one changes the original
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/numpy/indexing.ipynb (2-D, 3-D, negative indexing)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/slicing.ipynb (negative slicing, step, 2-D slicing)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/copy_and_view.ipynb (copy, view, base)"}
verified: false
---
# Indexing and slicing in n dimensions, copies and views

Selecting parts of an array is the most common NumPy operation: a batch of images, one feature column, the
last time step. This lesson covers the syntax and one trap that causes silent bugs: **views**.

## Indexing: one index per axis

```python
import numpy as np

a = np.array([10, 20, 30, 40])
a[0], a[-1]          # 10, 40       negative counts from the end

m = np.array([[1, 2, 3],
              [4, 5, 6]])
m[1, 2]              # 6            row 1, column 2
m[-1, -1]            # 6
m[1]                 # [4 5 6]      fewer indices than axes → a whole row
```

Write `m[1, 2]`, not `m[1][2]`. Both give 6, but the second makes a temporary row first.

A 3-D array is a stack of 2-D arrays. Read the indices left to right, from the outer axis to the inner one:

```python
t = np.arange(24).reshape(2, 3, 4)   # 2 blocks, each 3 rows × 4 columns
t[1, 0, 2]          # block 1, row 0, column 2  → 14
t[0]                # the whole first 3×4 block
```

An image batch in PyTorch has shape `(batch, channels, height, width)`. `x[0, 2]` is the blue channel of the first image.

## Slicing: start:stop:step on each axis

The rules are the same as for Python lists. `stop` is excluded, and missing parts default to the whole axis:

```python
a = np.arange(10)    # [0 1 2 3 4 5 6 7 8 9]
a[2:5]               # [2 3 4]
a[:3], a[7:]         # [0 1 2], [7 8 9]
a[::2]               # [0 2 4 6 8]
a[-3:]               # [7 8 9]      the last three
a[::-1]              # reversed

m = np.arange(12).reshape(3, 4)
m[:, 0]              # first column        → shape (3,)
m[:, :1]             # first column, kept 2-D → shape (3, 1)
m[1:, 2:]            # bottom-right block  → shape (2, 2)
m[::2, ::2]          # every other row and column
```

An integer index **removes** an axis, and a slice **keeps** it. Compare `m[:, 0]` (shape `(3,)`) with `m[:, :1]` (shape
`(3, 1)`). This difference explains many shape errors.

## Views and copies

A slice does **not** copy the data. It returns a **view**: a new array object that looks into the same memory.

```python
a = np.arange(5)
v = a[1:4]          # a view
v[0] = 99
a                   # [ 0 99  2  3  4]   the original changed!
v.base is a         # True: v borrows a's memory

c = a[1:4].copy()   # an independent copy
c[0] = -1
a                   # unchanged
c.base is None      # True: c owns its data
```

```
 a    [ 0 | 99 | 2 | 3 | 4 ]      one block of memory
 v         └────────────┘          view: same memory, different start and length
 c    [ -1 | 2 | 3 ]               copy: its own memory
```

Python lists behave the other way: `lst[1:4]` is a copy. Code that moves from lists to NumPy can therefore change
data it did not mean to.

Which operations give which:

| View (shares memory) | Copy (new memory) |
|---|---|
| basic slices `a[1:4]`, `m[:, 0]` | `.copy()` |
| `reshape` (when possible), `ravel` (when possible), `.T` | `flatten()` |
| | boolean and integer-list indexing `a[a > 2]`, `a[[0, 2]]` (next lesson) |

Rule of thumb: when you slice an array and plan to change the slice, call `.copy()` first, unless you *want*
to edit the original.

## Summary

- One index per axis: `m[row, col]`, `t[block, row, col]`. Negative indices count from the end.
- Slices use `start:stop:step` on each axis. An integer drops an axis; a slice keeps it.
- Slices and reshapes are views. Writing into a view writes into the original. Use `.copy()` to break the link.
- `x.base is None` tells you that `x` owns its data.
