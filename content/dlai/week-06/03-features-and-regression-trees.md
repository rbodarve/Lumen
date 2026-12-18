---
id: w06-03-features-and-regression-trees
title: "More kinds of features, and trees that predict numbers"
week: 6
order: 3
minutes: 40
objectives:
  - one-hot encode a feature with more than two values
  - find the best threshold for a numeric feature
  - grow a regression tree by variance reduction
  - say what a leaf of a regression tree predicts
sources:
  - {id: dlai-slides-mls, scope: "C2_W4.pdf p. 54-59 (one-hot encoding), p. 60-62 (continuous features), p. 63-66 (regression trees)"}
verified: false
---
# More kinds of features, and trees that predict numbers

So far every feature had two values, and the tree predicted a class. Real data has features with many values, features that are
numbers, and targets that are numbers. All three need only small changes to the algorithm.

## Features with more than two values: one-hot encoding

Suppose the ear shape can be pointy, floppy or oval. A split has only two sides, so the tree cannot use the feature directly. Replace it
with one **binary** feature per value (C2_W4.pdf p. 56-57):

| Ear shape | Pointy ears | Floppy ears | Oval ears |
|---|---|---|---|
| pointy | 1 | 0 | 0 |
| oval | 0 | 0 | 1 |
| floppy | 0 | 1 | 0 |

A feature with $k$ values becomes $k$ features, and exactly one of them is 1 in each row. Hence the name **one-hot**. The tree can now
split on "pointy ears or not", "oval ears or not", and so on.

One-hot encoding also suits neural networks and logistic regression (p. 59). Do not number the values instead (pointy = 1, floppy = 2,
oval = 3). A model that multiplies by weights would read this as an order and a distance: as if oval were "more" than pointy. A binary
feature such as the face shape needs only one column: round = 1, not round = 0.

In scikit-learn, `OneHotEncoder(handle_unknown="ignore")` does this. With `"ignore"`, a value that was not in the training data becomes
a row of zeros instead of an error.

## Numeric features: choose a threshold

Add the weight of each animal in pounds:

| Weight | 7.2 | 7.6 | 8.4 | 8.8 | 9.2 | 10.2 | 11 | 15 | 18 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Cat | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |

A split on a number asks "weight ≤ t?". Each threshold $t$ is a candidate split with its own information gain (p. 62):

| Threshold | Left | Right | Gain |
|---|---|---|---|
| 8 | 2 of 2 cats | 3 of 8 | 0.24 |
| 9 | 4 of 4 cats | 1 of 6 | **0.61** |
| 13 | 5 of 7 cats | 0 of 3 | 0.40 |

Only the thresholds **between** two neighbouring values matter. Any $t$ between 8.8 and 9.2 gives the same groups. So sort the values and
try the midpoints: $m$ examples give at most $m - 1$ candidates. Then compare the best threshold with the other features. Here
weight ≤ 9 (gain 0.61) beats ear shape (0.28), so it becomes the root.

Try all nine midpoints and you find a tie: 10.6 also gains 0.61. Its left side has 5 cats of 6, and its right side has 0 of 4. This is
the same mix as at 9, with the sides swapped. A program keeps the first one it finds. Scikit-learn chooses 9.

## Regression trees: predicting a number

Now predict the **weight** from the three animal features (p. 64). Two changes turn the classifier into a regression tree:

1. **A leaf predicts the mean** of its training targets, instead of the majority class.
2. **Splits reduce the variance** of the targets, instead of the entropy.

$$\text{variance reduction} = \text{Var}(\text{root}) - \left( w^{\text{left}}\, \text{Var}(\text{left}) + w^{\text{right}}\, \text{Var}(\text{right}) \right)$$

The variance at the root is 20.51. The three splits (p. 66):

| Split | Left weights | Var | Right weights | Var | Reduction |
|---|---|---|---|---|---|
| Ear shape | 7.2, 7.6, 8.4, 9.2, 10.2 | 1.47 | 8.8, 11, 15, 18, 20 | 21.87 | **8.84** |
| Face shape | 7.2, 7.6, 8.4, 10.2, 15, 18, 20 | 27.80 | 8.8, 9.2, 11 | 1.37 | 0.64 |
| Whiskers | 7.2, 8.4, 8.8, 9.2 | 0.75 | 7.6, 10.2, 11, 15, 18, 20 | 23.32 | 6.22 |

Ear shape wins again. The slides then split both branches on the face shape (p. 65). The four leaves predict the means:

| Leaf | Weights | Prediction |
|---|---|---|
| pointy, round | 7.2, 8.4, 7.6, 10.2 | 8.35 |
| pointy, not round | 9.2 | 9.2 |
| floppy, round | 15, 18, 20 | 17.67 |
| floppy, not round | 8.8, 11 | 9.9 |

A regression tree predicts a **step function**. All examples in a leaf get the same number. A smooth trend needs many leaves, and a value
outside the training range is never predicted: no leaf mean is above 20.

The slides use the sample variance (divide by $n - 1$). Scikit-learn's `DecisionTreeRegressor` uses the mean squared error, which divides by
$n$. The numbers differ a little (9.12, 1.50 and 6.57), but here the ranking is the same.

## A note on the slides

C2_W4.pdf p. 56 calls the third ear shape "oval". On p. 59 the same column is called "round ears". It is the same feature.

## Summary

- A feature with $k$ values becomes $k$ binary features (one-hot). Do not number the values.
- A numeric feature splits at a threshold. Try the midpoints between sorted values and keep the one with the largest gain.
- A regression tree predicts the mean of a leaf and splits by variance reduction.
- Its predictions are steps, and never leave the range of the training targets.
