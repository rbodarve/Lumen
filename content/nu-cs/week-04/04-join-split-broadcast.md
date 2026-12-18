---
id: w04-04-join-split-broadcast
title: "Joining, splitting, iterating and broadcasting"
week: 4
order: 4
minutes: 45
objectives:
  - join arrays with concatenate, stack, hstack, vstack and dstack and predict the result shape
  - split arrays into equal or unequal parts
  - iterate over arrays, and explain why vectorised code is preferred
  - apply the broadcasting rules to arrays of different shapes
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/numpy/join.ipynb (concatenate, stack along rows, columns, depth)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/split.ipynb (1-D and 2-D splitting)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/iteration.ipynb; compilation.ipynb: Array Manipulation"}
verified: false
---
# Joining, splitting, iterating and broadcasting

Real data arrives in pieces: one batch per file, features from two tables, a train part and a test part. This lesson
covers how to glue arrays together and cut them apart. It ends with **broadcasting**, the rule that makes
`x - x.mean()` work.

## concatenate vs stack

`np.concatenate` joins along an axis that **already exists**. `np.stack` creates a **new** axis.

```python
import numpy as np

a = np.array([[1, 2], [3, 4]])     # shape (2, 2)
b = np.array([[5, 6], [7, 8]])

np.concatenate([a, b], axis=0)     # (4, 2): b's rows below a's
np.concatenate([a, b], axis=1)     # (2, 4): b's columns right of a's
np.stack([a, b])                   # (2, 2, 2): a new first axis, like a batch of two
np.stack([a, b], axis=-1)          # (2, 2, 2): a new last axis
```

The shortcuts are named by direction:

| Function | Same as | 1-D inputs `[1,2]`, `[3,4]` give |
|---|---|---|
| `np.vstack` | concatenate along rows (axis 0) | `[[1 2] [3 4]]`, shape (2, 2) |
| `np.hstack` | concatenate along columns (axis 1; axis 0 for 1-D) | `[1 2 3 4]`, shape (4,) |
| `np.dstack` | stack along depth (axis 2) | shape (1, 2, 2) |

The arrays must agree on every axis **except** the one you join along. If they do not, NumPy raises
"all the input array dimensions except for the concatenation axis must match exactly".

## Splitting

```python
x = np.arange(6)
np.array_split(x, 3)           # [array([0, 1]), array([2, 3]), array([4, 5])]
np.array_split(x, 4)           # sizes 2, 2, 1, 1: uneven is allowed
np.split(x, 4)                 # ValueError: split requires equal parts
np.split(x, [2, 5])            # cut BEFORE indices 2 and 5: [0 1], [2 3 4], [5]

m = np.arange(12).reshape(3, 4)
left, right = np.hsplit(m, 2)  # two (3, 2) halves
```

A train/test split is often `np.split(x, [int(0.8 * len(x))])`, after shuffling (next lesson).

## Iteration and vectorisation

You *can* loop over an array. A `for` loop over a 2-D array visits its rows:

```python
for row in m:                  # 3 rows
    ...
for v in np.nditer(m):         # every element, whatever the number of dimensions
    ...
for (i, j), v in np.ndenumerate(m):   # with the index
    ...
```

Use loops only when each step depends on the step before. Otherwise **vectorise**: write the operation on the
whole array, so the loop runs in compiled code. `(m * 2).sum()` is the vectorised version of a double loop.

## Broadcasting

Operations between arrays of **different** shapes work when the shapes are *compatible*. NumPy compares shapes
from the **right**. Two sizes are compatible when they are equal or one of them is 1. A missing dimension counts as 1.
Every size-1 axis is stretched to match, without copying memory.

```
 m      (3, 4)          m        (3, 4)         col     (3, 1)
 row       (4,)         col      (3, 1)         row        (4,)
 ───────────────        ─────────────────       ───────────────
 result (3, 4)  ✓       result   (3, 4)  ✓      result  (3, 4)  ✓  an "outer" table

 m      (3, 4)
 v         (3,)         4 vs 3, neither is 1  →  ValueError: operands could not be broadcast
```

```python
m = np.arange(12).reshape(3, 4).astype(float)
m - m.mean(axis=0)                  # (3,4) - (4,)   centres each column
m / m.sum(axis=1, keepdims=True)    # (3,4) / (3,1)  each row now sums to 1
np.arange(3)[:, None] * np.arange(4)   # (3,1) * (4,) → a 3×4 multiplication table
```

`keepdims=True` keeps the reduced axis with size 1, so that the result broadcasts back. `x[:, None]` (or
`x.reshape(-1, 1)`) turns a 1-D array into a column. Feature scaling, softmax and distance matrices are all
written this way.

## Summary

- `concatenate` joins along an existing axis; `stack` adds a new one. `vstack`/`hstack`/`dstack` are the directional shortcuts.
- `array_split` allows uneven parts; `split` needs equal parts or a list of cut indices.
- Loop only when steps depend on each other; otherwise vectorise.
- Broadcasting compares shapes from the right: sizes must be equal or 1. Use `keepdims=True` and `[:, None]` to line shapes up.
