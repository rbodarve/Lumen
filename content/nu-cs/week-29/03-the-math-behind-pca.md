---
id: w29-03-the-math-behind-pca
title: "The math behind PCA: variance, covariance and eigenvectors by hand"
week: 29
order: 3
minutes: 45
objectives:
  - compute a variance with n and with n - 1 and say which one scikit-learn's PCA reports
  - explain with two mirror-image datasets why covariance is needed beyond the variances
  - find the eigenvalues and eigenvectors of a 2 × 2 covariance matrix and read them as PCA
  - follow the deck's five steps on standardized Iris and match scikit-learn's numbers
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/Principal Component Analysis (Math).pdf (dimensionality reduction with housing data, mean, variance, covariance as the sum of products of coordinates, covariance matrix, linear transformation, eigenvalues and eigenvectors, steps 1 to 5)"}
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/implementation (Iris PCA notebook, the copy that loads the data with as_frame=True)"}
verified: false
---
# The math behind PCA: variance, covariance and eigenvectors by hand

The "Principal Component Analysis (Math)" deck builds PCA from school statistics: a mean, a variance, a covariance, and then eigenvectors. Lessons 01 and 02 used PCA as a tool. This lesson does the arithmetic once by hand, so the numbers in a PCA table stop being magic.

## One dimension: mean and variance

The deck places five houses, A to E, on a line at positions 1 to 5 (think of a single feature, such as number of rooms). The mean is 3, at house C. Houses B and D are 1 away; A and E are 2 away. The squared distances are 4, 1, 0, 1, 4, and they sum to 10.

The variance is the average squared distance, but "average" has two versions:

- Divide by n = 5: the population variance, 2.0. This is NumPy's default `var()`, and `StandardScaler` uses it.
- Divide by n − 1 = 4: the sample variance, 2.5. This is what scikit-learn's `PCA.explained_variance_` reports.

The difference is small for large n, but it explains a puzzle you will meet. After `StandardScaler`, each column has variance 1 by the n rule. PCA then reports variances by the n − 1 rule, so for standardized Iris (n = 150, 4 columns) the eigenvalues sum to 4 × 150 / 149 ≈ 4.027, not 4.

## Two dimensions: why covariance

The deck shows two scatter plots with the same spread along x and the same spread along y, yet one cloud rises and the other falls. Variances cannot tell them apart. A concrete pair:

- Cloud P: (−2, −2), (−1, −1), (0, 0), (1, 1), (2, 2).
- Cloud Q: the same x values, with y negated: (−2, 2), (−1, 1), (0, 0), (1, −1), (2, −2).

Both have variance 2.5 in x and in y. The deck's extra measure is the sum of products of coordinates, taken after centring. For P every product is positive, and the sum is 10; for Q it is −10. Divided by n − 1, that is the covariance: +2.5 for P, −2.5 for Q.

The covariance matrix collects all of these numbers:

| | x | y |
|---|---|---|
| x | var(x) | cov(x, y) |
| y | cov(x, y) | var(y) |

For P it is [[2.5, 2.5], [2.5, 2.5]]; for Q it is [[2.5, −2.5], [−2.5, 2.5]].

## Eigenvectors: directions the matrix only stretches

The deck treats the covariance matrix as a linear transformation: multiplying a vector by it moves the vector. Most vectors turn. An eigenvector does not turn; it only stretches, and the stretch factor is its eigenvalue.

For cloud P, the vector (1, 1) times the matrix gives (5, 5): same direction, stretched by 5. The vector (1, −1) gives (0, 0): stretched by 0. So the eigenvalues are 5 and 0, with unit eigenvectors (1, 1)/√2 and (1, −1)/√2. Read as PCA:

- PC1 points along (0.707, 0.707) and has variance 5, all of the variance (2.5 + 2.5).
- PC2 points across the line and has variance 0: P lies exactly on a line.

For Q the two directions swap roles: PC1 is (0.707, −0.707). The eigenvalues equal the variance along each principal axis, and they always sum to the total variance, the trace of the matrix.

## The deck's five steps

1. Move the centre of the data to the origin (subtract the column means).
2. Compute the covariance matrix.
3. Find its eigenvectors and eigenvalues.
4. Choose the most important eigenvectors: those with the largest eigenvalues.
5. Project the data onto the chosen eigenvectors. With one eigenvector, two-dimensional data becomes one-dimensional.

Step 5 is a dot product: each centred row times the eigenvector gives that row's score. In code, step 4 has a trap. `np.linalg.eigh` returns eigenvalues in ascending order, so its first column is the least important direction.

## The five steps on Iris

The Course Materials copy of the Iris notebook loads the data with `as_frame=True`, so `X` is a DataFrame with named columns; otherwise it matches the copy week 26 used. Standardize the four columns and follow the five steps. The eigenvalues are 2.938, 0.920, 0.148 and 0.021. They equal scikit-learn's `explained_variance_`, and the eigenvectors equal its `components_` up to sign. The first two shares are 2.938 / 4.027 = 0.730 and 0.920 / 4.027 = 0.229, so a 2-D Iris plot keeps about 96% of the variance, far more than the 28.5% of the digits plot in lesson 02.

```python
import numpy as np
from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler

Z = StandardScaler().fit_transform(load_iris().data)   # step 1 (and scaling)
C = np.cov(Z, rowvar=False)                            # step 2, n - 1
vals, vecs = np.linalg.eigh(C)                         # step 3
order = vals.argsort()[::-1]                           # step 4: largest first
scores = Z @ vecs[:, order[:2]]                        # step 5: project
print(vals[order].round(3), vals.sum().round(3))       # sums to 4.027
```
