---
id: w16-05-bagging-random-forests
title: "Bagging and random forests: averaging away variance"
week: 16
order: 5
minutes: 40
objectives:
  - explain why averaging independent models reduces variance without raising bias
  - draw a bootstrap sample and derive the 63.2% / 36.8% in-bag and out-of-bag shares
  - describe bagging and the random forest's second source of randomness (feature subsets)
  - use the out-of-bag score as a free validation estimate
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/lecture11.pdf (ensemble learning, bias/variance tradeoff, reduce variance without increasing bias, bagging, random forests)"}
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/Loan_Approval_Prediction_using_Random_Forest.ipynb (introduction)"}
verified: false
---
# Bagging and random forests: averaging away variance

Lesson 1 ended with the lecture's fourth way to tame an overfitting tree: instead of simplifying one tree, average many. The second half
of Sontag's lecture develops that idea, from the bias–variance trade-off to Leo Breiman's bagging and random forests.

## Why averaging helps

A fully grown tree has low bias (it can fit almost anything) and high variance (it changes a lot with the training set). The lecture's
key fact: **averaging reduces variance** when the predictions are independent. If each of B models has variance σ² and they are
independent, their average has variance σ²/B. The bias stays the same, because each model is aiming at the same target.

The catch, as the lecture says: there is only one training set. Where do many different models come from?

## Bootstrap samples

Breiman's answer (1994) is the **bootstrap**: from a training set D of N examples, build D′ by drawing N examples **at random with
replacement**. Some examples appear twice or more; others not at all.

The chance that a given example is never drawn is (1 − 1/N)ᴺ:

| N | (1 − 1/N)ᴺ |
|--:|--:|
| 10 | 0.349 |
| 100 | 0.366 |
| 1000 | 0.368 |

As N grows this approaches 1/e ≈ **0.368**. So each bootstrap sample contains about **63.2%** of the distinct examples, and about
36.8% are left out. One bootstrap draw of N = 1000 indices with NumPy contained 622 distinct examples, close to the theory.

## Bagging

**Bagging** (bootstrap aggregating):

1. Create k bootstrap samples D₁ … D_k.
2. Train a separate classifier on each.
3. Classify a new example by majority vote (or average the predicted probabilities; regression averages the predictions).

The trees differ because their training sets differ. Bagging helps most for unstable, high-variance models such as deep trees, and
little for stable ones such as logistic regression.

## Random forests: a second source of randomness

Bagged trees are still correlated. If one feature is strongly predictive, nearly every tree puts it at the root, and their errors
overlap. Averaging correlated models removes less variance than the σ²/B ideal.

A **random forest** adds the lecture's second source of randomness, "random input vectors": at **each node**, the best split is chosen
from a random sample of m features instead of all of them. scikit-learn's default for classification is m = √(number of features),
rounded down; with 30 features that is 5. Trees are forced to try other features, they become less alike, and their average gains
more. `RandomForestClassifier(max_features=None)` turns this off and gives plain bagging.

## Out-of-bag evaluation

Each tree never saw about 36.8% of the training rows. Predict each row using only the trees that did not train on it, and you get the
**out-of-bag (OOB)** score: a validation estimate that costs no extra data. Set `oob_score=True`.

## Measured on noisy moons

On lesson 1's moons data (200 training points, 200 test points):

| model | test accuracy |
|:--|--:|
| one full tree | 0.885 |
| bagging, 100 trees | 0.895 |
| random forest, 100 trees | 0.895 |
| random forest's OOB estimate (training data only) | 0.885 |

The accuracy gain is modest here: 2 more correct points of 200. The variance gain is larger. Train on 20 different moons samples of 200 points each, and record the
predicted probability of class 1 at 50 fixed points along a line through the data (x from −1.5 to 2.5, y = 0.25). Averaged over those points, the variance of the
prediction across training sets is **0.088** for a single tree and **0.022** for a 100-tree forest: four times smaller. The forest's
answer depends much less on which training set it happened to get.

On the breast-cancer data with 200 trees, OOB accuracy is 0.965 with m = √30 (5 features per split) and 0.958 with all 30 features
(bagging). That is 4 rows of 569, so on this data the random feature subsets help a little at most.

```python
from sklearn.ensemble import RandomForestClassifier

rf = RandomForestClassifier(n_estimators=200, oob_score=True, random_state=0).fit(X, y)   # X, y: your data
print(rf.oob_score_)
```

## Costs

- Interpretability: a forest of 100 trees cannot be read like one tree. Feature importances (lesson 6) are a partial substitute.
- Compute and memory grow with the number of trees, although trees train independently and in parallel (`n_jobs=-1`).
- Adding trees does not make a forest overfit more in the usual sense; it makes the average more stable. Each tree's own depth
  still matters.

## Common mistakes

- Expecting bagging to help a stable model. It mainly helps high-variance learners.
- Calling bagged trees a random forest. The per-node feature sampling is what makes it a forest.
- Ignoring the OOB score and holding out extra validation data the forest did not need.
