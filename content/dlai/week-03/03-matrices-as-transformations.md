---
id: w03-03-matrices-as-transformations
title: "Matrices as transformations: multiplication, inverse and area"
week: 3
order: 3
minutes: 50
objectives:
  - read the columns of a matrix as the places where the basis vectors land
  - multiply matrices, check their shapes and keep the order right
  - find the inverse of a 2x2 matrix and say when it does not exist
  - read the determinant as the factor by which areas change
sources:
  - {id: dlai-slides-math, scope: "C1_W3.pdf p. 148-261 (linear transformations, matrix multiplication, identity, inverse)"}
  - {id: dlai-slides-math, scope: "C1_W4.pdf p. 47-74 (determinant as area, negative determinants)"}
verified: false
---
# Matrices as transformations: multiplication, inverse and area

In lesson 1 a matrix stored equations. Here the same grid of numbers becomes a machine: a vector goes in, and another vector comes
out. A neural network is a chain of such machines, with a simple non-linear step between them.

## Matrix times vector

Each output number is the dot product of one row with the input:

$$\begin{bmatrix} 2 & -1 \\ 1 & 1 \end{bmatrix} \begin{bmatrix} 3 \\ 2 \end{bmatrix}
= \begin{bmatrix} 2 \cdot 3 - 1 \cdot 2 \\ 1 \cdot 3 + 1 \cdot 2 \end{bmatrix} = \begin{bmatrix} 4 \\ 5 \end{bmatrix}$$

So this matrix, call it $T$, sends the point (3, 2) to the point (4, 5). It does this to every point of the plane. The result is a
**linear transformation**: the origin stays in place, straight lines stay straight, and a grid of squares becomes a grid of equal
parallelograms.

## The columns tell you everything

Send in the two basis vectors, (1, 0) and (0, 1):

- $T$ sends (1, 0) to (2, 1), which is **column 1** of $T$;
- $T$ sends (0, 1) to (−1, 1), which is **column 2** of $T$.

Every other point is a mix of these two. The point (3, 2) is 3 steps of (1, 0) plus 2 steps of (0, 1). It lands on
$3 \cdot (2, 1) + 2 \cdot (-1, 1) = (4, 5)$, the same answer as before.

This also works backwards. If you know where the two basis vectors go, write those points as columns, and you have the matrix. For
example, a quarter turn to the left sends (1, 0) to (0, 1) and (0, 1) to (−1, 0), so

$$R = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}$$

## Multiplication means: one after the other

Apply $T$ first and then $R$. One single matrix does both steps, and it is the product $RT$:

$$RT = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix} \begin{bmatrix} 2 & -1 \\ 1 & 1 \end{bmatrix}
= \begin{bmatrix} -1 & -1 \\ 2 & -1 \end{bmatrix}$$

The number in row $i$ and column $j$ is the dot product of **row $i$ of the left matrix** with **column $j$ of the right matrix**.

**Read the product from right to left.** The matrix next to the vector acts first: $RTx = R(Tx)$.

**The order matters.** Turn first and then apply $T$, and you get another matrix:

$$TR = \begin{bmatrix} -1 & -2 \\ 1 & -1 \end{bmatrix} \neq RT$$

With ordinary numbers $3 \cdot 5 = 5 \cdot 3$. With matrices you may not swap.

## Shapes

Matrices do not have to be square. A matrix with $m$ rows and $n$ columns has the **shape** (m, n). The rule is:

```
(m, n) @ (n, p)  ->  (m, p)
     ^   ^
     these must be equal
```

The inner numbers must match, because each row meets each column in a dot product. Shape errors are among the most common errors
in deep learning code, so check shapes first.

A data table with 100 rows and 4 features has the shape (100, 4). A layer that makes 8 outputs from 4 inputs can be written as a
matrix of shape (4, 8). Then `X @ W` has the shape (100, 8): 100 rows, with 8 new numbers each.

```python
import numpy as np

T = np.array([[2, -1], [1, 1]])
R = np.array([[0, -1], [1, 0]])
print(T @ np.array([3, 2]))      # [4 5]
print(R @ T)                     # first T, then R
print((np.ones((100, 4)) @ np.ones((4, 8))).shape)   # (100, 8)
```

`T * R` is something else. It multiplies entry by entry and gives no error for two matrices of the same shape, so the mistake is
easy to miss.

**Why a network needs more than matrices.** Two layers in a row compute $W_2 W_1 x$. But $W_2 W_1$ is one single matrix, so the two
layers can do no more than one. A non-linear function between the layers prevents this. Week 5 continues from here.

## The identity and the inverse

The **identity matrix** $I$ has ones on the diagonal and zeros elsewhere. It changes nothing: $Ix = x$.

The **inverse** $T^{-1}$ undoes $T$: first $T$ and then $T^{-1}$ brings every point home, so $T^{-1}T = I$. For a 2×2 matrix there
is a formula. Swap the two diagonal entries, change the sign of the other two, and divide by the determinant:

$$\begin{bmatrix} a & b \\ c & d \end{bmatrix}^{-1} = \frac{1}{ad - bc} \begin{bmatrix} d & -b \\ -c & a \end{bmatrix}
\qquad
T^{-1} = \frac{1}{3} \begin{bmatrix} 1 & 1 \\ -1 & 2 \end{bmatrix}$$

The slides find the inverse in another way: write unknowns $a, b, c, d$ in the matrix, multiply, and solve the four equations
(p. 258-261). Both ways give the same matrix.

The formula divides by the determinant. **So a singular matrix has no inverse.** There is also a picture for it: a singular matrix
squeezes the whole plane onto a line or a point. Many points land on the same spot, and nobody can tell which one you started from.

In code, do not compute an inverse just to solve $Ax = y$. `np.linalg.solve(A, y)` is faster and loses less accuracy than
`np.linalg.inv(A) @ y`.

## The determinant is an area factor

The unit square has the corners (0, 0), (1, 0), (1, 1) and (0, 1), and its area is 1. $T$ turns it into a parallelogram with the
area $\det T = 2 \cdot 1 - (-1) \cdot 1 = 3$. Every other shape also becomes 3 times as large.

| Determinant | What happens to areas |
|---|---|
| 3 | they become 3 times as large |
| 1 | they stay the same; $R$, a pure turn, has determinant 1 |
| 0 | everything is squeezed flat: the matrix is singular |
| −3 | 3 times as large, and the plane is flipped over like a pancake |

An area is never negative. The minus sign only reports the flip: the basis vectors change from counter-clockwise to clockwise order.

The area picture explains a useful rule. Do two transformations, and the factors multiply: $\det(RT) = \det R \cdot \det T$. Here
that is $1 \cdot 3 = 3$. It also gives $\det(T^{-1}) = 1/3$, since the inverse must undo the growth.

## Summary

- Column 1 is where (1, 0) lands, and column 2 is where (0, 1) lands.
- In RT, T acts first. RT and TR are usually different.
- (m, n) @ (n, p) gives (m, p). Use `@`, not `*`.
- The inverse exists only if the determinant is not 0.
- The size of the determinant is the area factor, and its sign reports a flip.
