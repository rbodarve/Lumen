---
id: w10-02-matrices-for-regression
title: "Matrices for regression: the design matrix, matrix products and shapes"
week: 10
order: 2
minutes: 40
objectives:
  - multiply matrices by hand and with @ / np.dot, and predict the result's shape
  - build the design matrix X with a column of ones for the intercept
  - write all predictions of a linear model as one product ŷ = Xθ
  - compute XᵀX and Xᵀy for a small dataset by hand
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_normal_equation/matrix_multiplication.ipynb"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_normal_equation/regression_using_normal_equation_example.ipynb"}
verified: false
---
# Matrices for regression: the design matrix, matrix products and shapes

The course's matrix-multiplication notebook is short and dense. It multiplies a few small matrices, then works out by hand that a
line `z = 0.5x + 1` falls out of one matrix product. This lesson walks through the same ideas slowly, because the normal equation in
lesson 3 is nothing but these products.

## Matrix multiplication

For `C = A @ B`, entry `C[i, j]` is the dot product of **row i of A** with **column j of B**:

```
C[i, j] = Σₖ A[i, k] · B[k, j]
```

The shape rule follows: **(m × n) @ (n × p) → (m × p)**. The inner sizes must match. The outer sizes give the result.

```python
import numpy as np

A = np.array([[1, 1, 1],
              [1, 2, 3]])        # 2 × 3
B = np.array([[1, 1],
              [1, 2],
              [1, 3]])           # 3 × 2
A @ B                            # 2 × 2: [[3, 6], [6, 14]]
```

Check one entry by hand: row 2 of A is (1, 2, 3), column 2 of B is (1, 2, 3), so `C[1, 1] = 1 + 4 + 9 = 14`.

Three facts to keep:

- `A @ B` and `np.dot(A, B)` give the same result for 2-D arrays. `A * B` is different: it multiplies element by element.
- Order matters. `A @ B` here is 2 × 2, but `B @ A` is 3 × 3.
- The identity matrix `I` changes nothing: `[[1, 0], [0, 1]] @ [[4, 1], [2, 2]]` is `[[4, 1], [2, 2]]`.

## The design matrix

Take the notebook's tiny dataset: x = 1, 2, 3 and y = 1, 3, 2. A line predicts `ŷᵢ = b + m·xᵢ`. Put a **1** in front of every x
and stack the rows. That is the **design matrix**:

```
      ⎡1  1⎤          ⎡b⎤
X  =  ⎢1  2⎥     θ =  ⎣m⎦
      ⎣1  3⎦
```

Now every prediction at once is one product, **ŷ = Xθ**. Row i gives `1·b + xᵢ·m`. The column of ones is how the intercept rides
along. Forget it, and the model is forced through the origin.

With p predictors, X has n rows and p + 1 columns, and θ has p + 1 entries: the intercept first, then one slope per predictor. For
the pie data, X is 15 × 3.

```python
x = np.array([1, 2, 3])
X = np.c_[np.ones(len(x)), x]          # or np.column_stack
```

## XᵀX and Xᵀy

The transpose `Xᵀ` swaps rows and columns. Two products appear in every least-squares solution:

```
XᵀX = ⎡ n     Σx ⎤ = ⎡3   6⎤          Xᵀy = ⎡ Σy  ⎤ = ⎡ 6⎤
      ⎣ Σx   Σx² ⎦   ⎣6  14⎦                ⎣ Σxy ⎦   ⎣13⎦
```

That matrix `[[3, 6], [6, 14]]` is exactly the `A @ B` from above, because A was `Xᵀ` and B was `X`. Look at the entries: they are
the same sums (n, Σx, Σx², Σy, Σxy) that week 8's closed-form slope formula used. The matrix form simply keeps them organised, and it
scales to any number of predictors.

`XᵀX` is always square, (p + 1) × (p + 1), and symmetric. Its size depends on the number of **features**, not the number of rows.

## Checking a candidate θ

The notebook then tries θ = (b, m) = (1, 0.5) and multiplies:

```
⎡3   6⎤ ⎡1  ⎤   ⎡3·1 + 6·0.5 ⎤   ⎡ 6⎤
⎣6  14⎦ ⎣0.5⎦ = ⎣6·1 + 14·0.5⎦ = ⎣13⎦
```

The result equals Xᵀy. Lesson 3 shows why that equality, `XᵀXθ = Xᵀy`, is exactly the condition for the best line. So the
least-squares line for these three points is `ŷ = 1 + 0.5x`, and the prediction at x = 2 is 2.

## Common shape mistakes

| Mistake | Symptom |
|---|---|
| Forgetting the ones column | Fit is forced through (0, 0); slopes are wrong |
| `X * theta` instead of `X @ theta` | Broadcasting error, or a silently wrong n × (p+1) array |
| `y` as shape (n, 1) mixed with a 1-D θ | Results of shape (n, n) after subtraction |
| `X.T @ X` vs `X @ X.T` | (p+1) × (p+1) vs n × n: the second is huge and singular for n > p + 1 |

When a product surprises you, print `.shape` of every operand first.
