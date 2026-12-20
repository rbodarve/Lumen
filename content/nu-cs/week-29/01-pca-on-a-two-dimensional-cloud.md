---
id: w29-01-pca-on-a-two-dimensional-cloud
title: "PCA on a two-dimensional cloud: axes, variances and what one component throws away"
week: 29
order: 1
minutes: 45
objectives:
  - read components_ and explained_variance_ as directions and variances along them
  - show that the PCA transform without whitening is a shift plus a rotation, so it keeps distances
  - compute the share of variance lost when only the first component is kept
  - rebuild PCA from the covariance matrix and sort the eigenvectors correctly
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/implementation/Principal_Component_Analysis_In_Depth.ipynb (Introducing PCA, the 200-point example, drawing the principal axes, PCA as dimensionality reduction)"}
verified: false
---
# PCA on a two-dimensional cloud: axes, variances and what one component throws away

The "PCA In Depth" notebook in the course materials starts with the smallest useful example: 200 points in two dimensions with a clear linear trend. Everything later in the week (digits, the lifespan deck, the paper drafts) is this example with more columns. This lesson reads the example closely and corrects one sentence in it.

## The data and the fit

The notebook makes the cloud by multiplying 200 standard normal pairs by a random 2 × 2 matrix. Multiplying by a matrix stretches and shears the round cloud into a tilted ellipse. Then it fits `PCA(n_components=2)` and prints two attributes:

- `components_`: one row per principal axis. Each row is a unit vector in the original feature space. For the notebook's seed the first row is about (0.944, 0.329): the long axis of the ellipse points mostly along x, tilted upward.
- `explained_variance_`: the variance of the data along each axis. For the same seed it is about 0.763 and 0.019. Their shares, `explained_variance_ratio_`, are 0.976 and 0.024.

The rows are sorted by variance, largest first. The rows are also orthogonal: their dot product is zero. That is why the second axis, (−0.329, 0.944), is the first axis turned by 90 degrees.

## Drawing the axes

The notebook draws each axis as an arrow from the mean, with length `3 * sqrt(explained_variance_)`. The square root turns a variance into a standard deviation, so each arrow reaches three standard deviations along its axis. The notebook's text says the variance sets the "squared length"; the code is the precise version. Three standard deviations is a drawing choice, picked so the arrows reach the edge of the cloud.

## Shift and rotation, not scaling

The notebook calls the change from data axes to principal axes an affine transformation made of "translation, rotation, and uniform scaling". The first two are right. `PCA.transform` subtracts the mean (a translation) and multiplies by the orthonormal matrix `components_.T` (a rotation, possibly with a reflection). There is no scaling unless you pass `whiten=True`, which divides each component by its standard deviation.

You can test this. The distance of every point from the mean is the same before and after `transform`. A transform that scaled would change those distances. This matters later: k-means on all principal components gives the same clusters as k-means on the centred data, because distances are unchanged (week 25 made that point for project data).

## Keeping one component

`PCA(n_components=1)` keeps only the long axis. `transform` gives one number per point, and `inverse_transform` maps that number back to a point on the long axis. In the notebook's plot, the reconstructed points sit on a line through the cloud.

What was lost is the spread across the line. Its share of the total variance is exactly the discarded variance ratio: 0.024 for this seed. In general, the mean squared reconstruction error after keeping k components, divided by the total variance, equals one minus the cumulative ratio at k. The explained variance ratio is a direct measure of what reconstruction throws away.

## PCA without the class

The same numbers come from the covariance matrix:

1. Centre the columns.
2. Compute the covariance matrix with n − 1 in the denominator (scikit-learn uses n − 1 for `explained_variance_`).
3. Take its eigenvalues and eigenvectors.
4. Sort by eigenvalue, largest first. `np.linalg.eigh` returns them in ascending order, so this step is easy to forget.
5. The eigenvectors are the rows of `components_`, up to sign. The eigenvalues are `explained_variance_`.

The sign of each axis is arbitrary: v and −v describe the same line. scikit-learn fixes a sign by its own rule, so a hand-made version can disagree in sign and still be correct.

```python
import numpy as np
from sklearn.decomposition import PCA

rng = np.random.RandomState(1)
X = rng.rand(2, 2) @ rng.randn(2, 200)
X = X.T

pca = PCA(2).fit(X)
Xc = X - X.mean(axis=0)
vals, vecs = np.linalg.eigh(np.cov(Xc, rowvar=False))
order = vals.argsort()[::-1]              # eigh is ascending
print(vals[order], pca.explained_variance_)
print(vecs[:, order].T, pca.components_)  # equal up to sign
```
