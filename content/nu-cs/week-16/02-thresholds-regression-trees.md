---
id: w16-02-thresholds-regression-trees
title: "Real-valued features and regression trees"
week: 16
order: 2
minutes: 35
objectives:
  - explain why "one branch per numeric value" fails and how threshold splits fix it
  - compute IG*(Y|X), the best information gain over thresholds, using only midpoints
  - grow a regression tree by minimising the sum of squared errors in the children
  - recall the lecture's summary of what decision trees are good and bad at
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/lecture11.pdf (entropy example, conditional entropy, information gain, real-valued inputs, threshold splits, picking the best threshold, what you need to know)"}
verified: false
---
# Real-valued features and regression trees

ID3 in week 15 split a categorical attribute into one branch per value. Sontag's lecture asks what to do when a feature is a real
number, such as horsepower or a year. It also notes that trees are "presented for classification" but work for regression too. This
lesson covers both.

## A warm-up: the lecture's entropy example

The lecture's running example has six records with two boolean inputs X1, X2 and a label Y. Five records have Y = true, one has
Y = false:

  H(Y) = −(5/6)log₂(5/6) − (1/6)log₂(1/6) ≈ **0.65**.

Splitting on X1 puts 4 records on the true side (all Y = true, entropy 0) and 2 on the false side (one of each, entropy 1). The
**conditional entropy** is the weighted average:

  H(Y | X1) = (4/6)·0 + (2/6)·1 = **0.33**,

and the information gain is IG(X1) = H(Y) − H(Y | X1) ≈ 0.65 − 0.33 = **0.32**. A positive gain means the split reduces uncertainty.

## One branch per value is hopeless

A real-valued feature in a training set of n records usually has n distinct values. One branch per value would put every record in
its own leaf. The lecture calls this hopeless: a hypothesis with such a high branching factor shatters any data set and overfits.
It also says nothing about a new value that never appeared in training.

## Threshold splits

The fix is a binary test: **X < t** on one side, **X ≥ t** on the other. Two changes follow:

- Every numeric node has exactly two children. The tree is binary.
- The same feature may be tested again further down a path, with a different threshold. The lecture's car example splits on
  year < 78 near the root and on year < 70 lower down. Repeated thresholds carve one feature into several intervals.

## Which thresholds to try

There are infinitely many values of t, which "seems hard". It is not. Moving t through the empty space between two neighbouring
observed values changes nothing: the same records fall on each side. So, as in week 15's fruit example, only the **midpoints** between
sorted neighbours need checking. The lecture adds a further saving: an optimal split can only lie between two neighbours from
**different classes**. Between two records of the same class, moving the threshold from one side to the other cannot be the best
choice.

The lecture defines the score of a numeric feature as its best threshold's gain:

  H(Y | X:t) = P(X < t)·H(Y | X < t) + P(X ≥ t)·H(Y | X ≥ t)
  IG(Y | X:t) = H(Y) − H(Y | X:t)
  **IG\*(Y | X) = maxₜ IG(Y | X:t)**

Then numeric and categorical features compete on equal terms at each node.

## Regression trees

When Y is a number, entropy does not apply. A **regression tree** measures impurity by the spread of Y instead. Each leaf predicts
the mean of its training targets, and a split is scored by the **sum of squared errors** (SSE) around the two children's means. This is
scikit-learn's default `criterion="squared_error"` for `DecisionTreeRegressor`.

A small example: x = 1…8 with targets 5, 6, 5, 7, 20, 22, 21, 23.

| threshold | SSE of the two children |
|--:|--:|
| 1.5 | 418.9 |
| 2.5 | 327.8 |
| 3.5 | 173.9 |
| **4.5** | **7.75** |
| 5.5 | 167.2 |
| 6.5 | 316.8 |
| 7.5 | 403.4 |

The best split is x ≤ 4.5, the jump in the data. (scikit-learn sends x ≤ t to the left, the lecture sends x < t. At a midpoint no
record equals t, so the two rules agree on the training data.) Its leaves predict 5.75 and 21.5. `DecisionTreeRegressor(max_depth=1)` finds the same
threshold and the same two values. A deeper regression tree is a **step function**: piecewise constant, with jumps at the thresholds.
It cannot extrapolate. For x = 100, this stump still predicts 21.5.

## What you need to know (the lecture's summary)

- Decision trees are among the most popular ML tools: easy to understand, implement and use.
- They are cheap to train, because the greedy heuristic avoids the NP-hard search for the best tree.
- Information gain selects the attributes (ID3, C4.5, …).
- They work for classification, regression and density estimation.
- **Decision trees will overfit.** Use fixed depth, early stopping or pruning, or an ensemble of different trees (random forests).

## Common mistakes

- Treating a numeric feature as categorical, with one branch per value.
- Assuming each feature appears once per path. Numeric features are often split several times.
- Expecting a regression tree to follow a trend beyond the training range. It predicts a constant there.
