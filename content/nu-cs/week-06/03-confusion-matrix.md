---
id: w06-03-confusion-matrix
title: "The confusion matrix: TP, FP, FN and TN"
week: 6
order: 3
minutes: 35
objectives:
  - define true positive, false positive, false negative and true negative for a chosen positive class
  - fill in a binary confusion matrix from labels and predictions
  - read confusion matrices in both layouts (rows = predicted, or rows = actual as in scikit-learn)
  - read a multiclass confusion matrix to find which classes are confused
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/Evaluation of Classification Models.pdf (evaluation of classification models, confusion matrix, comparing two classifiers)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/implementation/evaluation_metrics.ipynb (confusion_matrix)"}
verified: false
---
# The confusion matrix: TP, FP, FN and TN

Accuracy says how often a classifier is right. It does not say *how* it is wrong, and different mistakes have different costs.
Missing a tumour is worse than a false alarm. Blocking a real email is worse than letting one spam through. The **confusion matrix**
counts each kind of outcome separately.

## Four outcomes

Choose one class as **positive** (the one you are trying to detect: "spam", "fraud", "has the disease"). Every test example then
falls into exactly one cell:

| | actually positive | actually negative |
|---|---|---|
| **predicted positive** | **TP** true positive: a correct detection | **FP** false positive: a false alarm |
| **predicted negative** | **FN** false negative: a miss | **TN** true negative: a correct rejection |

Read each name as *(was the prediction right?) + (what was predicted?)*. A false negative is a *wrong* prediction of *negative*:
the model said "no" to a real positive.

```python
y_true = ["spam", "spam", "ham", "ham", "spam", "ham", "ham", "spam"]
y_pred = ["spam", "ham",  "ham", "spam", "spam", "ham", "ham", "spam"]
# positive = spam:  TP = 3 (rows 0, 4, 7)  FN = 1 (row 1)  FP = 1 (row 3)  TN = 3 (rows 2, 5, 6)
```

TP + FN is the number of real positives (4). TP + FP is the number of predicted positives (4). All four cells add up to the
number of test examples (8).

## Two layouts: check which one you are reading

The course slides put **predicted** classes on the rows and **actual** classes on the columns, as in the table above.
**scikit-learn does the opposite**: rows are **actual**, columns are **predicted**, and classes are sorted.

```python
from sklearn.metrics import confusion_matrix
confusion_matrix(y_true, y_pred, labels=["spam", "ham"])
# [[3 1]      row "actual spam": 3 predicted spam (TP), 1 predicted ham (FN)
#  [1 3]]     row "actual ham":  1 predicted spam (FP), 3 predicted ham (TN)

# with 0/1 labels (positive = 1), ravel gives the four counts in this order:
tn, fp, fn, tp = confusion_matrix([0, 1, 1, 0], [0, 1, 0, 1]).ravel()   # 1 1 1 1
```

The two layouts are transposes of each other. The diagonal (correct predictions) is the same in both, but FP and FN swap places.
Always check the axis labels before you read off an error count. `ConfusionMatrixDisplay.from_predictions(y_true, y_pred)` draws
the matrix with labelled axes.

## Comparing classifiers

Two models tested on the same 300 examples:

| | KNN | Random forest |
|---|---|---|
| TP / FN | 120 / 40 | 145 / 15 |
| FP / TN | 35 / 105 | 20 / 120 |

The forest has more on the diagonal (265 vs 225 correct) **and** fewer of both error types, so it is better outright. Often the
comparison is mixed: one model has fewer misses and the other fewer false alarms. Choosing between them then depends on the
cost of each error. The next lesson turns the four counts into metrics that make that trade-off explicit.

## Multiclass confusion matrices

With $k$ classes, the matrix is $k \times k$. In scikit-learn's layout, cell $(i, j)$ counts examples of actual class $i$ that were
predicted as class $j$. The diagonal holds the correct predictions. A large off-diagonal cell shows *which* pair of classes the model
confuses:

```
                 predicted
              setosa  versicolor  virginica
 actual setosa    20       0          0
     versicolor    0      19          1
      virginica    0       2         18
```

Setosa is never confused. Errors happen only between versicolor and virginica, which overlap in the petal scatter plot (lesson
w05-06). The fix, if one is needed, is a feature that separates those two species.

## Summary

- Pick a positive class. TP = correct detection, FP = false alarm, FN = miss, TN = correct rejection.
- The course slides use rows = predicted; scikit-learn uses rows = actual. FP and FN swap places between them.
- `confusion_matrix(y_true, y_pred, labels=[...])`; for 0/1 labels, `.ravel()` gives tn, fp, fn, tp.
- In a multiclass matrix, large off-diagonal cells show which classes are confused.
