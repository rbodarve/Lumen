---
id: w03-01-systems-determinant-rank
title: "Systems of equations: singular matrices, determinant and rank"
week: 3
order: 1
minutes: 45
objectives:
  - tell apart systems with one solution, no solution and infinitely many solutions
  - write a system as a matrix and decide if the matrix is singular
  - compute the determinant of a 2x2 matrix and read it as a test for dependent rows
  - explain rank as the number of independent pieces of information
sources:
  - {id: dlai-slides-math, scope: "C1_W1.pdf p. 162-218 (geometric singularity, systems as matrices, linear dependence, determinant)"}
  - {id: dlai-slides-math, scope: "C1_W2.pdf p. 166-217 (rank, rank and the solution space)"}
verified: false
---
# Systems of equations: singular matrices, determinant and rank

A model learns numbers from data. A system of linear equations is the smallest version of that task: some facts go in, some
unknown numbers come out. This lesson asks one question about such a system: **do the facts hold enough information to find the
unknowns?** The same question returns in machine learning when two columns of a data set say the same thing.

## Three kinds of system

A coffee costs $c$ pesos and a roll costs $r$ pesos. You find two receipts.

| | Receipt 1 | Receipt 2 | What you can conclude |
|---|---|---|---|
| A | 2c + r = 130 | c + r = 80 | c = 50, r = 30: one solution |
| B | c + r = 80 | 2c + 2r = 160 | receipt 2 repeats receipt 1: infinitely many solutions |
| C | c + r = 80 | 2c + 2r = 170 | the receipts disagree: no solution |

The slides use these words for the three cases:

- **complete** (A): every equation adds new information;
- **redundant** (B): an equation repeats what you already know;
- **contradictory** (C): the equations cannot all be true.

Draw each equation as a line, with $c$ on one axis and $r$ on the other. A solution is a point on both lines. In A the lines cross
once. In B they are the same line. In C they are parallel and never meet.

## The right-hand side does not decide singularity

B and C have the same left-hand sides. Only the totals differ. In both, the lines have the same slope, so they can never cross at
exactly one point. A system like this is **singular**. A system whose lines cross once is **non-singular**.

So we can drop the totals and keep only the coefficients, in a **matrix** (a grid of numbers). One row is one equation, and one
column is one unknown:

$$A = \begin{bmatrix} 2 & 1 \\ 1 & 1 \end{bmatrix} \qquad B = C = \begin{bmatrix} 1 & 1 \\ 2 & 2 \end{bmatrix}$$

$A$ is a non-singular matrix. The matrix of B and C is singular. This is why the slides set all the totals to 0: it moves both
lines so that they pass through the origin, and it changes no slope.

Be careful with the wording. "Singular" means "not exactly one solution". To know whether a singular system has zero solutions or
infinitely many, you must look at the totals again.

## Linear dependence

In the singular matrix, row 2 is 2 times row 1. The rows are **linearly dependent**: one of them can be built from the other. In
$A$ no row is a multiple of the other, so the rows are **linearly independent**.

With three or more rows the idea is wider. A row is also dependent when it is a *combination* of other rows, for example row 3 =
row 1 + row 2. No single row has to be a multiple of another one.

## The determinant

You do not need to search for the multiple. For a 2×2 matrix one number gives the answer:

$$\det \begin{bmatrix} a & b \\ c & d \end{bmatrix} = ad - bc$$

**The matrix is singular exactly when its determinant is 0.**

Here is why. Suppose row 2 is $k$ times row 1, so $c = ka$ and $d = kb$. Then $ad - bc = a(kb) - b(ka) = 0$.

- $A$: $2 \cdot 1 - 1 \cdot 1 = 1$, so $A$ is non-singular.
- $B$: $1 \cdot 2 - 1 \cdot 2 = 0$, so $B$ is singular.

Watch the signs. For rows (3, −2) and (4, 1) the determinant is $3 \cdot 1 - (-2) \cdot 4 = 11$, not $-5$.

## Rank: how much information is there?

Singular is a yes/no answer. **Rank** is a finer one: it counts the independent rows.

| Matrix rows | Information | Rank | Solutions when all totals are 0 |
|---|---|---|---|
| (2, 1) and (1, 1) | two facts | 2 | one point (dimension 0) |
| (1, 1) and (2, 2) | one fact, said twice | 1 | a line (dimension 1) |
| (0, 0) and (0, 0) | nothing | 0 | the whole plane (dimension 2) |

The two dimensions always add up to the number of unknowns:

$$\text{rank} = \text{number of unknowns} - \text{dimension of the solution space}$$

Each independent fact removes one direction of freedom. A square matrix is non-singular when it has **full rank**, which means
that its rank equals its number of rows.

## The same thing in NumPy

NumPy is Python's library for arrays of numbers. Three functions do the work of this lesson:

```python
import numpy as np

A = np.array([[2, 1], [1, 1]])        # a list of rows
totals = np.array([130, 80])

print(np.linalg.det(A))               # about 1.0
print(np.linalg.matrix_rank(A))       # 2
print(np.linalg.solve(A, totals))     # [50. 30.]
```

For the singular matrix, `np.linalg.solve` stops with `LinAlgError: Singular matrix`.

**A trap: do not test `det == 0` on decimals.** Take the rows (0.1, 0.2, 0.3), (0.4, 0.5, 0.6) and (0.7, 0.8, 0.9). Row 3 equals
2 × row 2 − row 1, so the matrix is singular. NumPy's determinant is 6.7e-18, not 0, because a computer rounds decimals. A test
for exactly 0 says "non-singular", which is wrong. `matrix_rank` allows for rounding and correctly returns 2.

## Why machine learning cares

**Repeated columns.** A data set has a height in centimetres and the same height in metres. One column is 100 times the other, so
the second one adds no information. Linear regression then has infinitely many equally good answers for the two weights. That is
system B again.

**Compression.** A matrix with a low rank needs far fewer numbers. A 100×100 image stores 10,000 numbers. A rank-5 version can be
stored as a 100×5 matrix times a 5×100 matrix, which is only 1,000 numbers. The slides show this effect on a photo. You will meet
the same idea in week 9 as LoRA, which fine-tunes a large model with small low-rank matrices.

## Summary

- A system has one solution, no solution or infinitely many. Singular means "not exactly one".
- Only the coefficients decide singularity. The totals decide between none and infinitely many.
- The determinant of a 2×2 matrix is ad − bc. It is 0 exactly when the rows are dependent.
- Rank counts independent rows. Use `matrix_rank`, not `det == 0`, on decimals.

Extra practice: the determinant quiz (C1_W1.pdf p. 217) and the rank quiz (C1_W2.pdf p. 216). The answers are on the next page of
each file.
