---
id: w03-04-eigenvectors-pca
title: "Eigenvectors, eigenvalues and the idea of PCA"
week: 3
order: 4
minutes: 50
objectives:
  - explain what an eigenvector and its eigenvalue are
  - find both by hand for a 2x2 matrix
  - use an eigenbasis to apply a matrix without multiplying by it
  - explain how PCA uses eigenvectors, and two ways in which it can mislead
sources:
  - {id: dlai-slides-math, scope: "C1_W4.pdf p. 4-17 (idea of PCA), p. 205-281 (eigenbasis, eigenvalues and eigenvectors)"}
  - {id: tb-principal-component-analysis-can-negatively-impact-science, scope: "Whole post"}
verified: false
---
# Eigenvectors, eigenvalues and the idea of PCA

A matrix usually turns an arrow and changes its length. But most matrices have a few special directions in which **nothing turns**:
the matrix only stretches. These directions tell you what the matrix really does. They are also the key to PCA, the standard way to
make a wide data set narrower.

## Directions that do not turn

Take

$$A = \begin{bmatrix} 4 & 1 \\ 2 & 3 \end{bmatrix}$$

- $A$ sends (1, 1) to (5, 5). That is 5 times (1, 1).
- $A$ sends (1, −2) to (2, −4). That is 2 times (1, −2).
- $A$ sends (1, 0) to (4, 2). This arrow turned, so (1, 0) is not special.

A non-zero vector $v$ with $Av = \lambda v$ is an **eigenvector** of $A$. The number $\lambda$ (lambda) is its **eigenvalue**, the
stretch factor. Here (1, 1) has the eigenvalue 5, and (1, −2) has the eigenvalue 2.

Only the direction counts. If (1, 1) is an eigenvector, then (3, 3) and (−1, −1) are too, with the same eigenvalue.

## An eigenbasis makes the matrix easy

The two eigenvectors point in different directions, so every point is a mix of them. Together they form an **eigenbasis**.

Take the point (4, 1). It equals $3 \cdot (1, 1) + 1 \cdot (1, -2)$. Now $A$ only has to stretch each part:

$$A \begin{bmatrix} 4 \\ 1 \end{bmatrix} = 5 \cdot 3 \begin{bmatrix} 1 \\ 1 \end{bmatrix} + 2 \cdot 1 \begin{bmatrix} 1 \\ -2 \end{bmatrix}
= \begin{bmatrix} 17 \\ 11 \end{bmatrix}$$

No matrix multiplication was needed, only two ordinary ones. The gain is large when you apply $A$ many times. After 10 times, the
first part has grown by $5^{10}$ and the second by only $2^{10}$. The direction with the largest eigenvalue wins. So if you start
with almost any arrow and apply $A$ again and again, the arrow turns toward (1, 1).

## Finding eigenvalues by hand

We look for numbers $\lambda$ for which $Av = \lambda v$ has a solution other than the zero vector. Move everything to one side:

$$(A - \lambda I)\,v = 0$$

This is a system of equations with all totals 0. The zero vector always solves it. From lesson 1 you know when it has more
solutions: exactly when the matrix is **singular**, so when its determinant is 0.

$$\det \begin{bmatrix} 4 - \lambda & 1 \\ 2 & 3 - \lambda \end{bmatrix} = (4 - \lambda)(3 - \lambda) - 2 = \lambda^2 - 7\lambda + 10
= (\lambda - 5)(\lambda - 2)$$

This is the **characteristic polynomial**. Its zeros are the eigenvalues, 5 and 2.

A quick check for every 2×2 matrix:

- the eigenvalues add up to the sum of the diagonal (the **trace**): 5 + 2 = 4 + 3;
- the eigenvalues multiply to the determinant: 5 · 2 = 4 · 3 − 1 · 2.

## Finding the eigenvectors

Put each eigenvalue back into $Av = \lambda v$.

- $\lambda = 5$: $4x + y = 5x$, so $y = x$. Choose (1, 1).
- $\lambda = 2$: $4x + y = 2x$, so $y = -2x$. Choose (1, −2).

The second row always gives the same condition. If it does not, the eigenvalue is wrong.

Not every matrix has two different eigenvector directions:

- A quarter turn moves every arrow, so it has no real eigenvalues. The formula gives a negative number under the square root.
- The matrix with rows (1, 1) and (0, 1) has the eigenvalue 1 twice, but only one direction, (1, 0).

A **symmetric** matrix (the same numbers above and below the diagonal) is always well-behaved. Its eigenvalues are real, and it has
a full set of perpendicular eigenvectors. The next section depends on this.

```python
import numpy as np

A = np.array([[4, 1], [2, 3]])
values, vectors = np.linalg.eig(A)
print(values)          # [5. 2.] (NumPy promises no order)
print(vectors[:, 0])   # [0.707 0.707], the direction (1, 1) with length 1
```

The eigenvectors are the **columns** of `vectors`, not the rows. NumPy scales them to length 1, and the sign can be either way. For
a symmetric matrix use `np.linalg.eigh`. It is more accurate, and it returns the eigenvalues from small to large.

## PCA: keep the direction with the most spread

Five students have these scores in two tests: (1, 2), (2, 1), (3, 4), (4, 3), (5, 5). The two scores go up together, so one number
per student could tell most of the story. **Principal component analysis** (PCA) finds the best direction for that number. The
slides show the goal: 2 dimensions become 1. Here is how eigenvectors reach it.

1. **Centre.** Subtract the mean of each column, here (3, 3).
2. **Compute the covariance matrix.** It holds the variance (spread) of each column on the diagonal, and shows how the columns
   vary together in the other places. Here its rows are (2.5, 2) and (2, 2.5). It is always symmetric.
3. **Find its eigenvectors.** The eigenvector with the largest eigenvalue is the direction with the most spread. Here it is (1, 1)
   with the eigenvalue 4.5. The other one is (1, −1) with 0.5.
4. **Project.** Scale the direction to length 1, and take its dot product with each centred row. Each student now has one number.

An eigenvalue is the variance along its direction. The first direction keeps 4.5 / (4.5 + 0.5) = **90%** of the total variance.

## Two ways in which PCA misleads

**Units.** Write the first test in points out of 500 instead of 5, so that its numbers become 100 times as large. Then the first
direction is almost exactly (1, 0), and it "explains" 99.996% of the variance. PCA did not find anything. It only noticed the
column with the big numbers. If the columns have different units, divide each one by its standard deviation first.

**The mix of the sample.** The post for this week reports on a study of PCA plots in genetics. The researcher changed only how many
people of each group were in the data, and the clusters moved. In a made-up data set, five people fewer in one group brought two clusters
much closer together, and real data supported contradictory conclusions about ancestry. The reason is in step 2: a larger group has more weight
in the mean and in the covariance. Before you trust the groups in a 2D plot:

- repeat the analysis on other samples of the data, and see if the groups stay;
- check how much variance the two directions keep, because the plot throws away all the others.

PCA also looks only at spread. It does not know which column helps to predict your target.

## Summary

- Eigenvector: a direction that the matrix does not turn. Eigenvalue: its stretch factor.
- Eigenvalues solve det(A − λI) = 0. Then solve (A − λI)v = 0 for each one.
- PCA = eigenvectors of the covariance matrix of centred data. The eigenvalues are variances.
- Scale columns with different units first, and report the share of variance that you keep.

Extra practice: the quiz in C1_W4.pdf p. 280 has another matrix. Its answer is on p. 281.
