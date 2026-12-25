---
id: w04-01-numpy-arrays
title: "NumPy arrays: why they are fast, dtypes, shape and reshape"
week: 4
order: 1
minutes: 40
objectives:
  - explain why NumPy arrays beat Python lists for numeric work
  - create arrays with array, zeros, ones, arange and linspace, and read ndim, shape, size and dtype
  - reshape arrays, including with -1, and flatten them
  - do element-wise arithmetic without loops
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/numpy/numpy.ipynb (why NumPy, installation)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/shape.ipynb (shape, reshape, the reshape error)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/numpy/compilation.ipynb: Basics, Arithmetic Operations"}
verified: false
---
# NumPy arrays: why they are fast, dtypes, shape and reshape

Every ML library you will use (pandas, scikit-learn, PyTorch) is built on the idea of **NumPy**: an
n-dimensional array of one numeric type, processed in compiled code. Machine learning is mostly
arithmetic on large arrays, so this is the foundation of the whole subject.

## Why not a Python list?

A Python list holds **pointers** to separate objects that can have any type. A NumPy array holds raw numbers
of **one** type, packed next to each other in memory:

```
 list  [ ptr ]─►int 1   [ ptr ]─►int 2   [ ptr ]─►int 3     scattered objects, type checked per item
 array [ 1 | 2 | 3 ]                                         one block, one dtype
```

That layout brings three things: much less memory, cache-friendly access (week 2's locality), and
operations that run as one compiled loop. The same sum is often 10-100× faster:

```python
import numpy as np
xs = list(range(1_000_000))
a = np.arange(1_000_000)
sum(xs)        # a Python loop over a million objects
a.sum()        # one call into compiled code
```

## Creating arrays

```python
np.array([1, 2, 3])                 # from a list: dtype int64 (int32 on Windows before NumPy 2)
np.array([[1, 2], [3, 4]])          # 2-D, from a list of lists
np.zeros((2, 3))                    # 2×3 of 0.0
np.ones(4)                          # [1. 1. 1. 1.]
np.arange(0, 10, 2)                 # [0 2 4 6 8]   like range, the end is excluded
np.linspace(0, 1, 5)                # [0.   0.25 0.5  0.75 1.  ]  5 evenly spaced, the end included
np.full((2, 2), 7)                  # filled with 7
np.eye(3)                           # 3×3 identity matrix
```

## The four attributes to check first

```python
m = np.array([[1, 2, 3], [4, 5, 6]])
m.ndim     # 2           number of dimensions (axes)
m.shape    # (2, 3)      size along each axis: 2 rows, 3 columns
m.size     # 6           total number of elements
m.dtype    # int64       the element type
```

Most bugs in ML code are **shape** bugs. Print `.shape` whenever you are unsure.

A **dtype** is fixed for the whole array. Mixing an int and a float in `np.array` gives floats. Change the
type with `astype`: `m.astype(np.float32)`. `float32` is the usual type for neural networks; it uses half
the memory of `float64`.

## Reshape and flatten

`reshape` gives a new view of the same data with a different shape (a copy only when a view is impossible). The total size must stay the same:

```python
a = np.arange(12)          # shape (12,)
a.reshape(3, 4)            # 3 rows × 4 columns
a.reshape(2, -1)           # -1 = "work it out": (2, 6)
a.reshape(3, 3)            # ValueError: cannot reshape array of size 12 into shape (3,3)
a.reshape(3, 4).ravel()    # back to 1-D (flatten() does the same but always copies)
```

`-1` is used constantly in ML code, for example `images.reshape(n_images, -1)` turns each 28×28 image into a row of 784 pixels.

## Element-wise arithmetic

Operators work **element by element**. No loops needed:

```python
x = np.array([1, 2, 3])
y = np.array([10, 20, 30])
x + y        # [11 22 33]
x * y        # [10 40 90]     element-wise, NOT a matrix product
x ** 2       # [1 4 9]
x @ y        # 140            dot product (1·10 + 2·20 + 3·30)
np.sqrt(x), np.exp(x), np.log(x)   # "ufuncs": functions applied to every element
x.sum(), x.mean(), x.std(), x.min(), x.argmax()
```

For 2-D arrays, aggregations take an **axis**: `m.sum(axis=0)` sums down the columns (result shape `(3,)`),
and `m.sum(axis=1)` sums along each row (result shape `(2,)`).

## Summary

- A NumPy array is one dtype in one memory block. That makes it small, cache-friendly and fast.
- Create with `array`, `zeros`, `ones`, `arange`, `linspace`. Check `ndim`, `shape`, `size`, `dtype`.
- `reshape` keeps the size (`-1` infers one dimension). `ravel` flattens.
- Operators are element-wise. `@` is the dot/matrix product. `axis=0` aggregates down columns, `axis=1` along rows.
