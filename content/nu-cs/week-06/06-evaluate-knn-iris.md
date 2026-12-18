---
id: w06-06-evaluate-knn-iris
title: "Evaluating KNN on Iris properly: k sweeps, pipelines and leakage"
week: 6
order: 6
minutes: 45
objectives:
  - evaluate a KNN classifier with a confusion matrix, a classification report and an accuracy-vs-k plot
  - explain why a single small test set gives a noisy estimate, and why choosing k on it is optimistic
  - prevent data leakage by fitting preprocessing inside a scikit-learn Pipeline
  - predict out-of-sample examples and interpret the result with predict_proba
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/implementation/iris_dataset_using_knn.ipynb (steps 1-7: load, visualise, split, create the model, evaluate, experimenting with different n values, out-of-sample prediction)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/Evaluation of Classification Models.pdf (comparing classifiers with the confusion matrix)"}
verified: false
---
# Evaluating KNN on Iris properly: k sweeps, pipelines and leakage

The course notebook builds a KNN classifier for Iris and then *evaluates* it: metrics, a confusion matrix, an experiment with
different numbers of neighbours, and a prediction for a new flower. This lesson repeats that evaluation and adds the
safeguards that make the numbers trustworthy.

## The evaluation, step by step

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, ConfusionMatrixDisplay

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, random_state=4, stratify=y)

model = KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred, target_names=load_iris().target_names))
ConfusionMatrixDisplay.from_predictions(y_test, y_pred)      # a labelled heat map
```

With this split, the test accuracy is about 0.97 (58 of 60 flowers). The two errors are both versicolor/virginica confusions,
as the scatter plot predicted.

## Experimenting with k

The notebook tries many values of `n_neighbors` and plots the test accuracy:

```python
import matplotlib.pyplot as plt

ks = range(1, 31)
scores = [KNeighborsClassifier(k).fit(X_train, y_train).score(X_test, y_test) for k in ks]
plt.plot(ks, scores, "o-"); plt.xlabel("k"); plt.ylabel("test accuracy")
```

Two cautions:

1. **The estimate is noisy.** With 60 test flowers, one flower is 1.7 percentage points. Different `random_state` values give
   different curves, and the "best" k jumps around: with `random_state` 0 to 4 it is 3, 1, 8, 3 and 6. Small differences between
   k values mean nothing.
2. **Choosing k on the test set is optimistic.** The k you pick is the one that happened to suit *these* 60 flowers, so its score
   overstates performance on new flowers. Choose k on a **validation** set (lesson w05-06, exercise 2), or better with
   **cross-validation**, which averages over several splits. Cross-validation is covered with the additional topics later in this
   subject. Touch the test set once, at the end.

## Data leakage and pipelines

KNN needs scaled features when units differ (lesson w06-02). The tempting code scales everything first:

```python
X_scaled = StandardScaler().fit_transform(X)            # LEAK: mean and std computed on test rows too
X_train, X_test, ... = train_test_split(X_scaled, y, ...)
```

The scaler has now seen the test rows: their means and spreads shaped the training features. This is **data leakage**:
information from the test set reaches training, and the test score becomes optimistic. In real projects, leakage is a common reason
why a model that "scored 95%" disappoints in production.

The fix: fit every preprocessing step on the **training data only**. A scikit-learn `Pipeline` does this automatically:

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

pipe = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))
pipe.fit(X_train, y_train)        # the scaler learns mean/std from X_train only
pipe.score(X_test, y_test)        # the test set is scaled with the training statistics
```

A pipeline behaves like a single model: `fit`, `predict` and `score` work as before, and cross-validation later refits the whole
pipeline inside each split.

## Out-of-sample predictions

The notebook's last step predicts flowers that are in no dataset:

```python
new = [[5.0, 3.4, 1.5, 0.2], [6.5, 3.0, 5.5, 2.0]]
pipe.predict(new)           # [0, 2] → setosa, virginica
pipe.predict_proba(new)     # e.g. [[1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]: neighbour vote shares
```

`predict_proba` shows how sure the vote was. A 0.6/0.4 split deserves less trust than 1.0/0.0. Also check that a new input lies in
the range of the training data. KNN will happily "classify" a flower with 50 cm petals by its nearest, but very distant, neighbours.

## Summary

- Evaluate with `classification_report` and `ConfusionMatrixDisplay`, not accuracy alone.
- A small test set gives noisy scores; do not read meaning into small differences between k values.
- Choose k on validation data or by cross-validation; use the test set once at the end.
- Fit scalers and other preprocessing on training data only. `make_pipeline(StandardScaler(), model)` prevents leakage.
- For new inputs, look at `predict_proba` and check that they lie within the training data's range.
