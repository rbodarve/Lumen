---
id: w05-06-ml-pipeline-knn
title: "The machine-learning pipeline, with k-nearest neighbours on Iris"
week: 5
order: 6
minutes: 45
objectives:
  - list the six steps of a basic ML pipeline and what can go wrong at each
  - represent examples as feature vectors and compare them with Euclidean and Manhattan distance
  - explain how k-nearest neighbours classifies, and the effect of k
  - train and evaluate a KNN classifier with scikit-learn on a held-out test set
sources:
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/machine-learning-pipeline/machine-learning-pipeline.ipynb (steps 1-6: import, load, visualise, split, create the model, test on new samples)"}
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/MIT slides/Introduction to Machine Learning.pdf (feature vectors, distance between animals, Minkowski metric)"}
verified: false
---
# The machine-learning pipeline, with k-nearest neighbours on Iris

The course notebook walks through a full supervised-learning project in six steps on the **Iris** dataset: 150 flowers,
4 measurements each, and 3 species. This lesson follows those steps with the 2026 scikit-learn API. It also explains the model
inside: **k-nearest neighbours** (KNN).

## The pipeline

```
 1 import ─► 2 load + understand ─► 3 visualise ─► 4 split train/test ─► 5 create + fit model ─► 6 evaluate + predict new
```

```python
from sklearn.datasets import load_iris          # ships with scikit-learn: no download
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score

iris = load_iris(as_frame=True)
df = iris.frame                                  # 4 feature columns + "target" (0, 1, 2)
df.describe(); df["target"].value_counts()       # step 2: 50 flowers per species, balanced

X = df[iris.feature_names].to_numpy()            # features: shape (150, 4)
y = df["target"].to_numpy()                      # labels:   shape (150,)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.4, random_state=4, stratify=y)

model = KNeighborsClassifier(n_neighbors=13)
model.fit(X_train, y_train)                      # step 5
y_pred = model.predict(X_test)
accuracy_score(y_test, y_pred)                   # step 6: fraction correct on unseen flowers
model.predict([[3, 5, 4, 2]])                    # a new flower that is in no table
```

Every scikit-learn model has the same interface: `fit(X, y)`, then `predict(X)`. Once you know one model, you can swap in another
in one line.

**Why split?** A model judged on its own training data can score 100% by memorising it. The test set stands in for future data.
It must stay unseen until the final evaluation. `stratify=y` keeps the class proportions equal in both parts.
`random_state` makes the shuffle reproducible (lesson w04-05).

**Step 3, visualise.** A scatter plot of petal length against petal width, coloured by species (lesson w04-06), shows that
*setosa* is separated from the others, while *versicolor* and *virginica* overlap a little. Before any training, that plot predicts
where the model's mistakes will be.

## Feature vectors and distance

Each flower is a point in 4-D space: its **feature vector** $(x_1, x_2, x_3, x_4)$. "Similar flowers" means "nearby points",
so we need a distance. The MIT lecture uses the **Minkowski** family:

$$d_p(\mathbf a, \mathbf b) = \Big(\sum_i |a_i - b_i|^p\Big)^{1/p}$$

- $p = 2$: **Euclidean** distance, the straight line.
- $p = 1$: **Manhattan** distance, the sum of absolute differences, like walking a city grid.

Scale matters. If one feature is in millimetres and another in metres, the millimetre feature dominates every distance. Standardise
the features first (week 4) whenever their units differ. Iris features are all in centimetres, so the notebook can skip this step.

## k-nearest neighbours

KNN has no training phase beyond storing the data. To classify a new point:

1. Compute its distance to every training point (week 4's broadcasting distance table).
2. Take the **k** nearest.
3. Predict the most common label among them (a majority vote).

```
           ●  ●            new point ✱ with k = 3:
        ●   ✱   ▲          its 3 nearest are ●, ●, ▲  →  predict ●
           ▲    ▲
```

The value of $k$ trades noise against detail:

- **small k** (k = 1): follows every noisy point. The model is *overfit*: perfect on the training data, worse on new data.
- **large k**: smooths too much. At k = n it always predicts the majority class: *underfit*.
- choose k by testing several values on data the model did not train on. Use odd k for two classes to avoid ties.

KNN is simple and needs no training, but each prediction compares with **all** stored points. That is slow for millions of
examples, and distances lose meaning with very many features. Later weeks build models that learn compact parameters instead.

## Summary

- Pipeline: import → load and inspect → visualise → split → fit → evaluate and predict.
- Judge a model only on a held-out test set. Use `stratify` and `random_state`.
- An example is a feature vector. Minkowski distance: p = 2 Euclidean, p = 1 Manhattan. Scale features with different units.
- KNN predicts the majority label of the k nearest training points. Small k overfits; large k underfits.
- scikit-learn: `model.fit(X_train, y_train)`, `model.predict(X_test)`, `accuracy_score(y_test, y_pred)`.
