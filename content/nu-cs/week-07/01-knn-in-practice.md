---
id: w07-01-knn-in-practice
title: "KNN in practice: choosing k, weighting votes, and KNN for regression"
week: 7
order: 1
minutes: 40
objectives:
  - classify a point by hand with KNN, computing the Euclidean distances
  - apply the rules of thumb for k (about √n, odd for two classes) and tune k properly
  - explain distance-weighted voting and KNN regression
  - list the strengths and weaknesses of KNN as a lazy learner
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/k-Nearest Neighbour (new).pdf (why KNN, what is KNN, choosing K, how the algorithm works: height/weight example)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/k-Nearest Neighbour (old).pdf (choosing k: sqrt(n), odd k)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/MIT Slides/Classification.pdf (6.0002 lecture 13: nearest neighbour, k-nearest neighbours, advantages and disadvantages)"}
verified: false
---
# KNN in practice: choosing k, weighting votes, and KNN for regression

KNN has appeared twice already: as the model in the Iris pipeline, and as the thing being evaluated last week. This lesson
covers the decisions you make when you actually use it.

## A worked example by hand

The course slides classify people as *Normal* or *Underweight* from height and weight, pretending we do not know the BMI
formula. Here is a similar example with our own numbers. A new person is 168 cm and 58 kg:

| person | height (cm) | weight (kg) | class | distance to (168, 58) |
|---|---|---|---|---|
| A | 165 | 52 | Underweight | √(3² + 6²) ≈ 6.7 |
| B | 172 | 65 | Normal | √(4² + 7²) ≈ 8.1 |
| C | 160 | 60 | Normal | √(8² + 2²) ≈ 8.2 |
| D | 175 | 55 | Underweight | √(7² + 3²) ≈ 7.6 |
| E | 180 | 75 | Normal | √(12² + 17²) ≈ 20.8 |

- k = 1: nearest is A → **Underweight**.
- k = 3: A, D, B → two Underweight, one Normal → **Underweight**.
- k = 5: three Normal, two Underweight → **Normal**.

The answer depends on k. That is why k needs care.

## Choosing k

The slides give two rules of thumb:

1. **k ≈ √n**, where n is the number of training examples (√100 = 10, √900 = 30). This is a starting point, not an answer.
2. **Odd k for two classes**, so that a vote cannot tie. (With three or more classes, ties can still happen. scikit-learn then picks
   the class that comes first.)

The real method is tuning (lesson w06-06): try a range of k on validation data, or with cross-validation, and pick a value from the
flat, high part of the curve. Small k gives a jagged boundary that follows noise (overfitting). Large k gives a smooth boundary that
ignores real detail (underfitting).

## Weighting the votes

With a plain vote, a neighbour at distance 0.1 counts as much as one at distance 10. **Distance weighting** gives each neighbour the
weight $1/d$:

```python
KNeighborsClassifier(n_neighbors=7, weights="distance")
```

In the example, with k = 5 and weights 1/d, Underweight gets 1/6.7 + 1/7.6 ≈ 0.28 and Normal gets 1/8.1 + 1/8.2 + 1/20.8 ≈ 0.29.
The far-away person E barely counts, and the vote becomes nearly even (Normal still wins, 0.29 to 0.28). Weighting makes the result less sensitive to the exact k.

## KNN for regression

KNN can predict numbers too: take the **mean** (or the distance-weighted mean) of the neighbours' target values.

```python
from sklearn.neighbors import KNeighborsRegressor
KNeighborsRegressor(n_neighbors=5).fit(X_train, y_train).predict(X_new)
```

Its predictions never go outside the range of the training targets. KNN cannot *extrapolate*: a house twice as large as any in
the data gets the price of the largest houses it has seen. Linear regression, from lesson 5 onwards, can extrapolate, rightly or
wrongly.

## A lazy learner: strengths and weaknesses

KNN does no work at training time: it just stores the data. All the work happens at prediction time. This is called **lazy**
(or instance-based) learning.

| Strengths | Weaknesses |
|---|---|
| no training step; adding data is instant | each prediction compares with every stored example: slow and memory-hungry for big data |
| no assumptions about the shape of the boundary | needs scaled features, and suffers when there are many irrelevant features |
| easy to explain: "these 5 similar cases were X" | gives no model of *why*; there are no parameters to inspect |
| works for classification and regression | the choice of distance and k matters a lot |

Data structures such as k-d trees (scikit-learn's `algorithm="auto"`) speed up the neighbour search, but the basic cost remains.

## Summary

- KNN: compute distances, take the k nearest, vote (classification) or average (regression).
- Start with k ≈ √n and odd k for two classes; then tune k on validation data.
- `weights="distance"` lets close neighbours count more.
- `KNeighborsRegressor` averages targets and cannot extrapolate.
- KNN is lazy: no training cost, but expensive predictions and no explanatory model.
