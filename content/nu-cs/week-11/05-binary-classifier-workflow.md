---
id: w11-05-binary-classifier-workflow
title: "A binary classifier end to end: pipeline, metrics, thresholds and ROC AUC done right"
week: 11
order: 5
minutes: 45
objectives:
  - build a scaled logistic-regression pipeline and evaluate it on a held-out test set
  - read accuracy, the confusion matrix, precision, recall and F1 for a logistic model
  - move the decision threshold to trade precision against recall
  - compute ROC AUC from predicted probabilities, not from 0/1 labels
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/ad-click/logistic-regression-for-binary-classification-task.ipynb (sections 3-6: prepare data, scikit-learn, performance measurement, ROC, tuning)"}
verified: false
---
# A binary classifier end to end: pipeline, metrics, thresholds and ROC AUC done right

The course's ad-click notebook is a full project. It predicts whether a site visitor clicks an ad from age, gender, area income, time on site and
internet usage. Then it scores the model with a confusion matrix, precision, recall, F1 and ROC AUC. Its data file is a Kaggle
download that is not in the course folder. This lesson runs the same workflow on a dataset that ships with scikit-learn:
**breast cancer Wisconsin** (569 tumours, 30 numeric measurements, labels malignant = 0 and benign = 1). Every step transfers to the
ad-click data, once its text columns are dropped or encoded.

## 1. Split, scale and fit in one pipeline

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_tr, y_tr)
```

`stratify=y` keeps the class ratio (212 malignant, 357 benign) the same in both parts. The test set has 171 tumours.

Why scale? Without the scaler, the default solver (lbfgs) stops at its 100-iteration limit with a `ConvergenceWarning`, and test
accuracy is 94.2%. With it, the solver converges and accuracy is **98.8%**. The features range from fractions to thousands, which
is week 10's narrow valley again.

## 2. The confusion matrix and its metrics

At the default threshold 0.5, on the test set (rows = actual, columns = predicted, scikit-learn's layout from week 6):

| | predicted malignant | predicted benign |
|---|---|---|
| **actual malignant** | 63 | 1 |
| **actual benign** | 1 | 106 |

With benign as the positive class (label 1): precision = 106/107 = 0.991, recall = 106/107 = 0.991, and F1 = 0.991. The notebook
prints the same quantities with `classification_report`.

Which error matters? Here, "predicted benign but actually malignant" (top right) is a missed cancer. The notebook makes the same
point with its own example: some tasks need high precision, others high recall.

## 3. Moving the threshold

`predict` thresholds `predict_proba(X)[:, 1]` at 0.5. Nothing forces 0.5. To catch more malignant tumours, require *stronger*
evidence before calling a tumour benign. That means raising the threshold on P(benign):

| Threshold on P(benign) | Missed malignant (actual 0, predicted 1) | Benign sent for follow-up (actual 1, predicted 0) | Precision (benign) | Recall (benign) |
|---|---|---|---|---|
| 0.3 | 3 | 0 | 0.973 | 1.000 |
| 0.5 | 1 | 1 | 0.991 | 0.991 |
| 0.7 | 1 | 6 | 0.990 | 0.944 |
| 0.9 | 0 | 16 | 1.000 | 0.850 |

At 0.9 no malignant tumour is called benign, at the cost of 16 benign ones flagged for follow-up. Choose the threshold from the costs
of the two errors, using validation data, not the test set.

## 4. ROC AUC: use probabilities

The ROC curve (week 6) plots the true-positive rate against the false-positive rate as the threshold sweeps from 1 to 0. Its area,
**AUC**, is the probability that a random positive gets a higher score than a random negative. It measures **ranking**, so it needs
scores.

The notebook computes

```python
roc_auc_score(y_test, lr_clf.predict(X_test))     # 0/1 labels
```

Passing hard labels collapses the curve to a single threshold, so the "area" is just the average of recall and specificity at 0.5.
On our model:

| Input to `roc_auc_score` | AUC |
|---|---|
| `model.predict(X_te)` (labels) | 0.9875 |
| `model.predict_proba(X_te)[:, 1]` (probabilities) | **0.9981** |

The label version understates the model and changes with the threshold. Always pass `predict_proba(...)[:, 1]` or
`decision_function(...)`.

## 5. Tuning

The notebook ends with a hyperparameter search over C and the solver. With a pipeline, name the step in the grid:

```python
from sklearn.model_selection import GridSearchCV
grid = GridSearchCV(model, {"logisticregression__C": [0.01, 0.1, 1, 10, 100]}, cv=5, scoring="roc_auc")
grid.fit(X_tr, y_tr)
```

The cross-validation runs on training data only, and the scaler is re-fitted inside each fold, so nothing leaks.

## Reading the coefficients

With standardised inputs, each weight is the change in log-odds of *benign* per standard deviation. The three largest, all negative,
are worst texture (−1.23), worst concave points (−1.00) and worst area (−0.95). Larger, more irregular tumours lower the odds of
benign, which is medically sensible. Correlated features share credit, as week 9 warned, so do not over-read single weights.
