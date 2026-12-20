---
id: w29-05-what-a-pair-of-0707-weights-says
title: "What a pair of 0.707 weights says: sign, strength and loadings"
week: 29
order: 5
minutes: 40
objectives:
  - show that two standardized features unrelated to the rest always get weights of about ±0.707
  - read the strength of their correlation from the two eigenvalues, not from the weights
  - convert weights into loadings and say why loadings show strength
  - treat tiny weights whose sign flips between runs as zero
sources:
  - {id: nu-ccadmacl, scope: "Paper/Drafts (explained variance ratio tables and feature loadings tables for RGBW means, rating and year in the earlier and later drafts; the sentences on PC2 and PC3 and the relationship between rating and year)"}
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/Introduction to Principal Component Analysis.pdf (loading scores)"}
verified: false
---
# What a pair of 0.707 weights says: sign, strength and loadings

Every draft of the poster paper has a table of PCA weights for six standardized features: the mean red, green, blue and white values of a poster, its rating and its year. PC1 has weights near 0.5 on the four colour means and near 0 on rating and year. PC2 and PC3 have weights near 0 on the colours and about ±0.707 on rating and year. The drafts read PC2 as "a negative relationship between rating and year" and PC3 as "a positive relationship".

Both components appear in every draft, with opposite signs on the pair, so both readings cannot be informative. This lesson shows why the pattern appears, and where the information about rating and year really is.

## Why 0.707 appears

Suppose two standardized features, a and b, are nearly uncorrelated with every other column. Their part of the covariance matrix is a 2 × 2 block [[1, r], [r, 1]], where r is their correlation. Lesson 03 found the eigenvectors of [[2.5, 2.5], [2.5, 2.5]]. The same algebra works for any r:

- (1, 1)/√2 is an eigenvector with eigenvalue 1 + r.
- (1, −1)/√2 is an eigenvector with eigenvalue 1 − r.

The eigenvectors do not depend on r at all. Their entries are always ±1/√2 ≈ ±0.707. Only the eigenvalues depend on r, and only the sign of r decides which direction comes first:

- If r < 0, the (1, −1) direction has the larger eigenvalue, so it comes first, with opposite signs.
- If r > 0, the (1, 1) direction comes first, with equal signs.

A simulation with four correlated colour columns and a rating-year pair (5,000 rows) confirms it:

| r(rating, year) | Weights of the first pair component | Its eigenvalue |
|---|---|---|
| −0.05 | (0.707, −0.707) | 1.07 |
| −0.90 | (0.707, −0.707) | 1.90 |
| +0.30 | (0.707, 0.707) | 1.31 |

A correlation of −0.05 and one of −0.90 give identical weights. The weights show the sign of r; they cannot show its size. The drafts' PC2 is right that r is negative, and silent on whether r matters. Week 26 used the eigenvalues to show that r is about −0.05 in the paper's data: practically no relationship. PC3 is just the other direction of the same 2 × 2 block, and it says nothing about a positive relationship.

## Strength lives in the eigenvalues

For an isolated standardized pair, the two eigenvalues are 1 + |r| and 1 − |r|. So

|r| = (larger − smaller) / (larger + smaller).

The ratio form also works when the eigenvalues carry the n − 1 factor from lesson 03, because the factor cancels. From explained variance ratios, multiply by the total variance first, or apply the same ratio directly to the two shares.

## Loadings show strength

The deck's "loading scores" and the drafts' "loadings" are the weights. A loading in the usual sense is a weight times the square root of the component's eigenvalue. For standardized data, a loading is approximately the correlation between the feature and the component scores.

For the pair above, the loading of rating on its first component is 0.707 × √1.05 ≈ 0.72 when r = −0.05, and 0.707 × √1.90 ≈ 0.97 when r = −0.90. Now the two cases look different: with r = −0.90 the component is almost the same thing as rating. Loadings show how much of a feature a component carries; weights only show the direction.

In scikit-learn: `loadings = pca.components_.T * np.sqrt(pca.explained_variance_)`. Each column's squared loadings sum to that component's eigenvalue, which is the check lesson 04 applied to the lifespan deck.

## Signs that flip

The sign of a whole component is arbitrary. scikit-learn fixes it by an internal rule, and a different sample can flip it. Compare the drafts: the earlier one gives red a weight of −0.0066 on PC3, a later one +0.0060. That was not a change in the data's meaning. A weight of 0.006 is zero within sampling noise, so its sign is noise too. Two habits follow:

1. Never interpret the sign of a whole component alone. Interpret signs relative to each other inside one component: "rating and year move in opposite directions on PC2".
2. Treat small weights as zero. A weight below 0.1 contributes less than 1% of the component's squared length.

```python
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(0)
base = rng.normal(size=5000)
colours = np.c_[[base + 0.3 * rng.normal(size=5000) for _ in range(4)]].T
pair = rng.multivariate_normal([0, 0], [[1, -0.9], [-0.9, 1]], size=5000)
pca = PCA().fit(StandardScaler().fit_transform(np.c_[colours, pair]))
print(pca.components_[1].round(3))        # about (0, 0, 0, 0, 0.707, -0.707)
loadings = pca.components_.T * np.sqrt(pca.explained_variance_)
print(loadings[4:, 1].round(2))           # about (0.97, -0.97)
```
