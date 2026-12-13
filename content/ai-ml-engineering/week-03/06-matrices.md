---
id: w03-06-matrices
title: "Matrices as transformations"
week: 3
order: 6
minutes: 50
objectives:
  - read a matrix as a linear transformation (where the basis vectors land)
  - multiply matrices and vectors with @, and check shapes before you do
  - explain matrix multiplication as composition, and why order matters
  - interpret the determinant and inverse, and solve Ax = b with NumPy
  - recognise that a neural-network layer is a matrix multiplication
sources:
  - {id: yt-3b1b-essence-linear-algebra, scope: "Chapters 3-8: linear transformations, matrix multiplication, 3-D, determinant, inverse/column space/null space, non-square matrices"}
  - {id: mml-book, scope: "2.2 Matrices (multiplication, inverse, transpose)", page: 28}
  - {id: mml-book, scope: "2.3 Solving Systems of Linear Equations", page: 33}
  - {id: mml-book, scope: "2.7 Linear Mappings", page: 54}
verified: true
---
# Matrices as transformations

A grid of numbers can look like bookkeeping. The idea that makes linear algebra click, and the heart
of 3Blue1Brown's series, is that **a matrix is a transformation of space**: it moves every vector to
a new place, keeping grid lines straight, parallel and evenly spaced, and keeping the origin fixed.

## A matrix records where the basis vectors go

In 2-D, the columns of a 2x2 matrix say where the basis vectors `[1, 0]` and `[0, 1]` land:

```python
import numpy as np
A = np.array([[2, -1],
              [1,  1]])
# column 0 = [2, 1]: where [1, 0] goes
# column 1 = [-1, 1]: where [0, 1] goes
```

Every other vector follows, because `[x, y]` is x of the first basis vector plus y of the second, and
the transformation keeps that relationship. So

$$A\begin{bmatrix}x\\y\end{bmatrix} = x\begin{bmatrix}2\\1\end{bmatrix} + y\begin{bmatrix}-1\\1\end{bmatrix}$$

```python
v = np.array([1, 2])
A @ v            # [0 3]  =  1*[2, 1] + 2*[-1, 1]
```

Some transformations worth knowing by their matrices:

| Matrix | Effect |
|---|---|
| `[[2, 0], [0, 2]]` | scale everything by 2 |
| `[[0, -1], [1, 0]]` | rotate 90° anticlockwise |
| `[[1, 1], [0, 1]]` | shear (slide the top sideways) |
| `[[1, 0], [0, -1]]` | reflect across the x-axis |

## Shapes: check them before you multiply

`A @ B` requires the **inner** dimensions to match: `(m, n) @ (n, p)` gives `(m, p)`.

```python
W = np.ones((3, 5))
x = np.ones(5)
(W @ x).shape      # (3,): 5 inputs in, 3 outputs out
np.ones((3, 5)) @ np.ones((3, 5))   # ValueError: inner dims 5 and 3 don't match
```

Writing the shapes next to your code (`# (batch, features) @ (features, hidden) -> (batch, hidden)`)
is the single best habit for avoiding bugs in ML code. Shape errors are the most common errors in deep learning.

## Multiplication is composition, so order matters

Applying transformation B and then A is one combined transformation, the matrix `A @ B`. It's read
right to left: `A @ B @ v` means "B first, then A". Since "rotate then shear" differs from "shear then
rotate", **matrix multiplication isn't commutative**: in general `A @ B != B @ A`.

```python
R = np.array([[0, -1], [1, 0]])    # rotate 90°
S = np.array([[1, 1], [0, 1]])     # shear
S @ R                               # rotate, then shear
R @ S                               # shear, then rotate: a different matrix
```

It is associative, so `(A @ B) @ C == A @ (B @ C)`, and the transpose rule is `(A @ B).T == B.T @ A.T` (up to float rounding).

## The determinant: how much area changes

The **determinant** is the factor by which a transformation scales area (volume in 3-D):

```python
np.linalg.det(np.array([[2, 0], [0, 2]]))   # 4.0: areas grow 4x
np.linalg.det(np.array([[1, 1], [0, 1]]))   # 1.0: a shear preserves area
np.linalg.det(np.array([[1, 2], [2, 4]]))   # 0.0: squashes the plane onto a line
```

A negative determinant means the orientation flipped, like a mirror. A **zero** determinant means the
transformation squashes space into a lower dimension, so information is lost and can't be undone. That
links to last lesson: a zero determinant means the columns are linearly dependent (rank below full).

## Inverses and solving systems

If the determinant isn't zero, the transformation can be undone by the **inverse** `A⁻¹`, with
`A⁻¹ A = I` (the identity, which changes nothing: `np.eye(n)`).

A system of linear equations is the question "which vector `x` does A send to `b`?":

$$\begin{aligned} 2x - y &= 0 \\ x + y &= 3 \end{aligned} \quad\Longleftrightarrow\quad A x = b$$

```python
b = np.array([0, 3])
x = np.linalg.solve(A, b)     # [1. 2.]  (matches A @ [1, 2] = [0, 3] from above)
np.allclose(A @ x, b)         # True: always check
```

Use `np.linalg.solve`, not `np.linalg.inv(A) @ b`: it's faster and more accurate numerically. If A is
singular (determinant 0), there's no unique answer, and `solve` usually raises `LinAlgError`. Don't rely on that alone:
float rounding can turn the zero into a tiny number, and then `solve` returns huge, meaningless values. Check that
`np.linalg.matrix_rank(A)` equals the number of columns when you aren't sure.

## Non-square matrices and neural networks

A 3x2 matrix sends 2-D vectors into 3-D; a 2x3 matrix squashes 3-D into 2-D. Non-square matrices change
dimension, and that's exactly what a neural-network layer does:

```python
rng = np.random.default_rng(0)
X = rng.normal(size=(4, 3))   # a batch of 4 samples, 3 features each
W = rng.normal(size=(3, 2))   # layer weights: 3 inputs -> 2 outputs
b = np.zeros(2)               # bias, broadcast over the batch
H = X @ W + b                 # (4, 3) @ (3, 2) + (2,) -> (4, 2)
```

Notice that this 3x2 matrix `W` goes from 3 features to 2, the opposite of `A @ v` above. The reason is that each sample is
a **row** of `X`, so it multiplies `W` from the left. `x @ W` gives the same numbers as `W.T @ x`, and `W.T` is 2x3.

Deep learning is largely this line, repeated with non-linear functions in between (week 6). The
"attention" in transformers (week 7) is also built from matrix products. You now know most of the
linear algebra they need.

## Summary

- A matrix's columns are where the basis vectors land; `A @ v` is the matching combination of columns.
- `(m, n) @ (n, p) -> (m, p)`: check inner dimensions and write shapes in comments.
- `A @ B` means "B, then A"; order matters (not commutative) but grouping doesn't (associative).
- The determinant scales area; 0 means information is lost (dependent columns, no inverse).
- Solve `Ax = b` with `np.linalg.solve` and verify with `np.allclose(A @ x, b)`.
- A neural-network layer is `X @ W + b`.

**Read next:** 3Blue1Brown chapters 3-8 (videos online or transcripts offline) and Mathematics for
Machine Learning sections 2.2, 2.3 and 2.7.
