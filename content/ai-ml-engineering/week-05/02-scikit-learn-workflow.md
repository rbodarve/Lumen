---
id: w05-02-scikit-learn-workflow
title: "The scikit-learn workflow"
week: 5
order: 2
minutes: 50
objectives:
  - use the estimator API (choose, instantiate, fit, predict, score) with any scikit-learn model
  - load the built-in offline datasets and arrange them as X and y
  - train k-nearest neighbours and logistic regression classifiers, and read predict_proba
  - use transformers (fit / transform) and chain them into a Pipeline
  - write a tiny estimator of your own that follows the same API
sources:
  - {id: python-data-science-handbook, scope: "Notebook 5.02: Introducing Scikit-Learn (data representation, the estimator API, supervised and unsupervised examples)"}
verified: true
---
# The scikit-learn workflow

**scikit-learn** is Python's standard library for classic machine learning. It's worth learning even in
the LLM era: it's the fastest way to build baselines, it does the splitting and metrics you'll use to
evaluate LLM systems, and every model shares **one consistent API**. Learn the pattern once and you can
use any of its hundreds of models. It's installed in your `datasci` environment (version 1.7).

## The data: X and y

scikit-learn ships small datasets that load **offline**:

```python
from sklearn.datasets import load_iris
X, y = load_iris(return_X_y=True)
X.shape, y.shape           # (150, 4), (150,)
```

Iris has 150 flowers, 4 measurements each (sepal and petal length and width) and 3 species (labels 0, 1, 2),
50 of each. Others you can use offline: `load_breast_cancer` (569 tumours, 30 features, benign or
malignant), `load_digits` (8×8 images of handwritten digits) and `load_diabetes` (a regression target).
(The `fetch_*` functions download data, so they won't work offline.) A pandas DataFrame works as `X` too.

## The estimator API in five steps

```python
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

# 0. hold some data back for testing (lesson 3 explains why and how)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)

model = KNeighborsClassifier(n_neighbors=5)   # 1-2. choose a model class, set hyperparameters
model.fit(X_train, y_train)                   # 3. learn from the training data
y_pred = model.predict(X_test)                # 4. predict new data
model.score(X_test, y_test)                   # 5. evaluate: 1.0 here (accuracy; iris is easy)
```

- **Hyperparameters** are settings you choose before training (`n_neighbors=5`), passed to the constructor.
- **Parameters** are what `fit` learns from data. They're stored in attributes ending in an underscore:
  `LogisticRegression().fit(...).coef_` holds the learned weights (shape `(3, 4)` for iris: one row per class).
- `fit` returns the model itself, so `model = KNeighborsClassifier().fit(X_train, y_train)` works.
- `score` is accuracy for classifiers and $R^2$ for regressors (lesson 5).

**k-nearest neighbours (k-NN)** is the simplest possible model: to classify a point, find the $k$ closest
training points (Euclidean distance, week 3) and take a majority vote. "Training" just stores the data.

Swap in a different model and nothing else changes:

```python
from sklearn.linear_model import LogisticRegression
model = LogisticRegression(max_iter=1000).fit(X_train, y_train)
model.predict_proba(X_test[:1])      # one row of class probabilities, summing to 1
```

**Logistic regression**, despite the name, is a classifier: a linear score per class ($X W + b$, like the
week 3 layer) followed by softmax (week 4), trained by minimising cross-entropy loss with a
gradient-based optimiser. It's the go-to first model for classification. `predict_proba` gives the class
probabilities; `predict` picks the most probable class.

## Transformers and Pipelines

Some objects don't predict; they **transform** data. They have `fit` (learn something from the training
data) and `transform` (apply it). `StandardScaler` learns each feature's mean and standard deviation and
then standardises (week 3):

```python
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler().fit(X_train)      # learns means and SDs from the TRAINING data only
X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)         # the test data reuses the training statistics
```

Doing this by hand is error-prone. A **Pipeline** chains transformers and a final model into one estimator:

```python
from sklearn.pipeline import make_pipeline
from sklearn.datasets import load_breast_cancer

Xb, yb = load_breast_cancer(return_X_y=True)
Xb_train, Xb_test, yb_train, yb_test = train_test_split(
    Xb, yb, test_size=0.25, random_state=0, stratify=yb)

pipe = make_pipeline(StandardScaler(), LogisticRegression())
pipe.fit(Xb_train, yb_train)       # fits the scaler, transforms, then fits the model
pipe.score(Xb_test, yb_test)       # ≈ 0.958; predict/score transform first, automatically
```

Without the scaler, the same logistic regression stops at its iteration limit with a `ConvergenceWarning`
and scores about 0.930. Its 30 features sit on wildly different scales: the smallest column averages 0.004
("fractal dimension error") and the largest averages 881 ("worst area"), a ratio of more than 200,000.
That's the long narrow valley from week 4's gradient descent lesson. The pipeline also prevents a subtle bug you'll meet in lesson 3: fitting
the scaler on test data.

## Unsupervised estimators follow the same pattern

```python
from sklearn.decomposition import PCA
X2 = PCA(n_components=2).fit_transform(X)    # week 4's PCA, in one line; shape (150, 2)

from sklearn.cluster import KMeans
labels = KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(X)
```

No `y` anywhere: `fit` learns from `X` alone.

## Summary

- Datasets: `load_iris`, `load_breast_cancer`, `load_digits`, `load_diabetes` work offline; `X` is (n_samples, n_features).
- Estimator API: instantiate with hyperparameters, then `fit`, `predict`, `score`. Learned parameters end in `_`.
- k-NN votes among the nearest training points; logistic regression is a linear layer + softmax, with `predict_proba`.
- Transformers: `fit` on training data, then `transform` both sets. `make_pipeline` chains them with a model.
- Scaling matters for gradient-trained models such as logistic regression, and for distance-based ones such as k-NN, where the
  feature with the largest numbers dominates the distance (on the breast-cancer split, scaling lifts k-NN from 0.916 to 0.951).

**Read next:** PDSH notebook 5.02, Introducing Scikit-Learn.
