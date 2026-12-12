---
id: w06-05-multiclass-thresholds
title: "Metrics for many classes, and the decision threshold"
week: 6
order: 5
minutes: 40
objectives:
  - compute per-class precision and recall in a multiclass problem
  - explain macro, weighted and micro averaging and when each is appropriate
  - read a scikit-learn classification_report
  - explain how moving the decision threshold trades recall against the false positive rate
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/implementation/evaluation_metrics.ipynb (precision, recall and F1 with averaging; confusion matrix; false positive rate)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/Evaluation of Classification Models.pdf (recall, specificity)"}
verified: false
---
# Metrics for many classes, and the decision threshold

Precision and recall were defined for one positive class. Iris has three classes, and digit recognition has ten. This lesson
extends the metrics to many classes. It then shows that a classifier's errors are not fixed: one setting, the **threshold**, moves
them between FP and FN.

## One-vs-rest: per-class metrics

Treat each class in turn as "positive" and all the others as "negative". Every class then gets its own precision, recall and F1.
For the Iris matrix of lesson w06-03:

```
                 predicted
              setosa  versicolor  virginica
 actual setosa    20       0          0
     versicolor    0      19          1
      virginica    0       2         18
```

- versicolor: precision = 19 / (0 + 19 + 2) = 19/21 ≈ 0.905 (its **column**); recall = 19 / 20 = 0.95 (its **row**)
- virginica: precision = 18 / 19 ≈ 0.947; recall = 18 / 20 = 0.90
- setosa: precision = recall = 1.0

## Averaging into one number

| Average | How | Use when |
|---|---|---|
| **macro** | the plain mean of the per-class scores | every class matters equally, including rare ones |
| **weighted** | the mean weighted by each class's **support** (number of true examples) | you want the score to reflect the class mix |
| **micro** | pool all TP, FP, FN across classes, then compute once | you care about overall per-example correctness |

For single-label multiclass problems, micro-averaged precision, recall and F1 all **equal accuracy**: every wrong prediction is
one FP (for the predicted class) and one FN (for the true class).

Macro averaging exposes a model that ignores a rare class. Weighted averaging hides it, because the rare class has little
weight. On imbalanced data, report macro scores, or the per-class table itself.

```python
from sklearn.metrics import f1_score, classification_report
f1_score(y_true, y_pred, average="macro")      # also "weighted", "micro"; average=None returns the per-class array
print(classification_report(y_true, y_pred))
```

`classification_report` prints precision, recall, F1 and support for every class, followed by the accuracy and the macro and
weighted averages. It is the standard first look at any classifier.

## Scores and the threshold

Most classifiers do not output only a label. They output a **score**, often a probability, and then compare it with a threshold
(0.5 by default for two classes):

```python
proba = model.predict_proba(X_test)[:, 1]      # P(positive) for each test example
y_pred = (proba >= 0.5).astype(int)            # what predict() does
y_pred_cautious = (proba >= 0.2).astype(int)   # flag more cases
```

For KNN with k = 5, `predict_proba` is simply the fraction of the 5 neighbours in each class: 0, 0.2, 0.4, … 1.0.

Moving the threshold moves examples between the cells of the confusion matrix:

```
 threshold ↓  (flag more)   TP ↑  FN ↓   →  recall ↑
                            FP ↑  TN ↓   →  false positive rate ↑, precision usually ↓
 threshold ↑  (flag less)   the opposite
```

The **false positive rate** (FPR) is $FP / (FP + TN) = 1 - \text{specificity}$: the fraction of real negatives that are wrongly
flagged. The course notebook computes it from the confusion matrix, since scikit-learn has no `fpr_score`.

Plotting recall (the true positive rate) against FPR for every threshold gives the **ROC curve**. The area under it (ROC AUC, from
`roc_auc_score(y_true, proba)`) summarises the classifier over *all* thresholds: 1.0 is perfect and 0.5 is random guessing. The
threshold itself is a business decision. Choose it from the costs of misses and false alarms (last lesson), and choose it on
validation data, not on the test set.

## Summary

- Multiclass metrics are computed one-vs-rest: precision from a class's column, recall from its row.
- Macro = plain mean (rare classes count fully); weighted = by support; micro = pooled (equals accuracy for single-label problems).
- `classification_report` shows per-class precision, recall, F1 and support, plus the averages.
- Classifiers produce scores; the threshold turns them into labels. Lower threshold → higher recall and higher FPR.
- FPR = FP / (FP + TN) = 1 − specificity. The ROC curve plots recall against FPR over all thresholds; AUC summarises it.
