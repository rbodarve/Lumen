---
id: w29-04-auditing-the-lifespan-deck
title: "Auditing the lifespan deck: what a loading table must satisfy"
week: 29
order: 4
minutes: 45
objectives:
  - explain why PCA on the inputs says nothing direct about the variance of lifespan
  - "list the checks a table of principal axes must pass: unit columns, orthogonal columns, shares that fit the column count"
  - rank features on a component by absolute weight, and catch a text that contradicts its own table
  - "prepare raw medical columns for PCA: split blood pressure, fix impossible values, note derived columns"
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/Introduction to Principal Component Analysis.pdf (what makes a person live longer, the eight factors table, PCA combines factors into principal components, 8 factors to 5 components, ranking by variance explained, PCA plot, scree plot, loading scores, summary, reference)"}
verified: false
---
# Auditing the lifespan deck: what a loading table must satisfy

The "Introduction to Principal Component Analysis" deck tells one story. A table lists people with their lifespan and eight factors: height, weight, average blood pressure, average heart rate, BMI, cholesterol, average cigarettes per day and sugar level. PCA turns the eight factors into five components, a scree plot ranks them, and a loading table says which factors drive each component. The deck credits a public explainer as its source.

The story is a fair picture of what PCA is for. Its numbers, though, are invented for illustration, and several of them could not come out of a real PCA. Checking them is good practice, because the same checks apply to any PCA table you meet in a paper, including the drafts in lesson 06.

## Claim 1: "50% of the variation of a person's lifespan can be explained by PC1"

PCA is unsupervised. It finds directions of large variance in the inputs, the eight factors, and never looks at lifespan. So PC1's 50% is 50% of the total variance of the eight factors. Whether PC1 predicts lifespan is a separate question, answered by a regression of lifespan on the component scores and its R². A direction can carry most of the input variance and almost none of the information about the target.

A second point follows: lifespan must stay out of the PCA. If it went in as a ninth column, the components would partly contain the target, and any later "PC1 predicts lifespan" result would be circular. Week 27 met the same trap in the poster app, where the components contained rating and year.

## Claim 2: eight factors, five components, 50 + 35 + 10 + 3 + 2 = 100%

The five shares sum to 100%. With eight factors there are eight components, and their shares always sum to 100%. Five shares summing to 100% means the last three components have zero variance: three exact linear relationships among the eight factors. BMI depends on height and weight, but through a ratio with a square, not a straight line, so even that does not give an exact zero. Real data would show something like 50, 35, 10, 2, 1, 1, 0.6, 0.4.

The deck also says that "ideally" 2 or 3 components reach about 90%. That is a hope, not a property of PCA. The digits in lesson 02 needed 21 components for 90%.

## Claim 3: the loading table

The final table gives eight rows (factors) and five columns (PC1 to PC5), every entry between 0.05 and 0.18. Two tests apply to any table of principal axes.

**Unit length.** If the columns are axis weights (scikit-learn's `components_` turned on its side), each column's squared entries sum to 1. If they are loadings in the usual sense, weights times the square root of the eigenvalue, the squared entries of a column sum to that component's eigenvalue. For standardized data, PC1 with 50% of eight units of variance has eigenvalue 4. The deck's PC1 column has squared entries summing to 0.143. It fits neither reading.

**Orthogonality.** Any two weight columns have a dot product of zero. A column with only positive entries can never be orthogonal to another column with only positive entries, because every product in the dot product is positive. The deck's PC1 and PC2 columns have a dot product of 0.126. In real PCA output, every column after the first has mixed signs.

## Claim 4: six factors "have high values" on PC1

Rank the PC1 column of the deck's own final table: blood pressure 0.18, heart rate 0.17, BMI 0.16, cholesterol 0.14, cigarettes 0.13, sugar 0.12, height 0.05, weight 0.05. The deck's text names all six of the higher factors and says height and weight contribute little. Here the text and the table agree. The problem is the word "high". The six weights lie between 0.12 and 0.18, so no factor stands out, and claim 3 showed that the table is not real PCA output. On a real component, "high" only means something relative to the other weights in the same column. (Earlier slides show the same table with rows misaligned, so check the final version before you quote a number.)

When you rank features on a real component, rank by absolute value. A weight of −0.6 matters as much as +0.6; the sign only says which end of the axis the feature pushes towards.

## Before any PCA: the raw table

The data table needs cleaning before PCA could run:

- **Blood pressure is two numbers.** Values such as 140/90 hold systolic and diastolic pressure. Split them into two numeric columns. PCA cannot use a string.
- **One value is impossible.** One entry reads 12/75. A systolic pressure of 12 is not survivable; it is almost certainly a typing slip for something like 120/75. Flag and fix such values before scaling, because PCA is sensitive to outliers (lesson 02).
- **BMI is derived.** BMI is weight divided by height squared. Keeping it next to height and weight adds a near-copy that inflates whatever component those three share.
- **Units differ.** Height in centimetres, cigarettes per day and sugar in mg/dL live on different scales. Standardize first, as week 26 showed with Iris.
- **The row count limits the components.** If the table held only the eight people shown, centred data would have at most seven non-zero components.

## A table check in code

```python
import numpy as np

def check_axes(W, tol=1e-2):
    """W: features x components, as weights. Returns two booleans."""
    W = np.asarray(W, float)
    unit = np.allclose((W ** 2).sum(axis=0), 1, atol=tol)
    gram = W.T @ W
    orthogonal = np.allclose(gram - np.diag(np.diag(gram)), 0, atol=tol)
    return unit, orthogonal
```

Run it on `pca.components_.T` and both are True. Run it on the deck's table and both are False.
