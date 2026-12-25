---
id: w06-04-classification-metrics
title: "Accuracy, precision, recall, specificity and F1"
week: 6
order: 4
minutes: 40
objectives:
  - compute accuracy, precision, recall, specificity and F1 from a confusion matrix
  - explain why accuracy misleads on imbalanced data
  - choose the metric that matches the cost of each error type in a given application
  - compute the metrics with scikit-learn
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/Evaluation of Classification Models.pdf (accuracy, precision, recall, specificity, F1-score)"}
  - {id: nu-ccmaclrl, scope: "2 - kNN/implementation/evaluation_metrics.ipynb (accuracy_score, precision_score, recall_score, f1_score)"}
verified: false
---
# Accuracy, precision, recall, specificity and F1

The confusion matrix holds four counts. Metrics condense them into rates between 0 and 1, each answering a different question.

## The five metrics

| Metric | Formula | Question it answers |
|---|---|---|
| **accuracy** | $\dfrac{TP + TN}{TP + TN + FP + FN}$ | What fraction of all predictions is right? |
| **precision** | $\dfrac{TP}{TP + FP}$ | When the model says "positive", how often is it right? |
| **recall** (sensitivity, true positive rate) | $\dfrac{TP}{TP + FN}$ | Of the real positives, how many does it find? |
| **specificity** (true negative rate) | $\dfrac{TN}{TN + FP}$ | Of the real negatives, how many does it correctly reject? |
| **F1** | $\dfrac{2 \cdot P \cdot R}{P + R}$ | A single score that is high only if precision **and** recall are high |

A way to remember them: precision divides by **everything predicted positive** ("everything I flagged"); recall divides by
**everything actually positive** ("everything that was really there"). In scikit-learn's layout (rows = actual), these are the
positive column and the positive row. In the course slides' layout (rows = predicted), it is the other way round.

Worked example: TP = 120, FN = 40, FP = 35, TN = 105 (the KNN model of last lesson).

- accuracy = 225 / 300 = 0.75
- precision = 120 / 155 ≈ 0.774
- recall = 120 / 160 = 0.75
- specificity = 105 / 140 = 0.75
- F1 = 2 · 0.774 · 0.75 / (0.774 + 0.75) ≈ 0.762

## Why accuracy misleads on imbalanced data

A dataset of 1 000 card payments contains 10 frauds. A "model" that always answers "not fraud" has

- accuracy = 990 / 1000 = **99%**
- recall = 0 / 10 = **0%**: it catches no fraud at all.

Accuracy rewards the majority class. Whenever classes are imbalanced (fraud, disease, defects, intrusions), report recall and
precision for the rare class, and compare against this "always majority" baseline.

## Choosing the metric from the cost of errors

Precision and recall usually trade off against each other. A model that flags more cases finds more positives (recall ↑) but
raises more false alarms (precision ↓).

| Application | Worse error | Favour |
|---|---|---|
| cancer screening, fraud alerts that a human reviews | a miss (FN) | **recall** |
| spam filter that deletes mail, recommending a costly treatment | a false alarm (FP) | **precision** |
| a balanced need, or a single number for comparing models | both | **F1** |
| medical test where healthy people must be cleared | false alarm in negatives | **specificity** |

F1 uses the **harmonic** mean, which is pulled towards the smaller value. Precision 1.0 with recall 0.1 gives an arithmetic mean
of 0.55 but F1 ≈ 0.18. You cannot score a high F1 by maximising only one of the two.

## In scikit-learn

```python
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

accuracy_score(y_true, y_pred)
precision_score(y_true, y_pred, pos_label="spam")   # pos_label: which class is positive
recall_score(y_true, y_pred, pos_label="spam")
f1_score(y_true, y_pred, pos_label="spam")
recall_score(y_true, y_pred, pos_label="ham")       # recall of the negative class = specificity
```

With 0/1 labels, `pos_label` defaults to 1. scikit-learn has no `specificity_score`. Compute it as the recall of the negative class,
or from `confusion_matrix(...).ravel()`. When a model predicts no positives at all, precision is $0/0$. scikit-learn then
returns 0 and warns; `zero_division=0` makes that choice explicit and silences the warning.

## Summary

- Accuracy = correct / all. Precision = TP / predicted positives. Recall = TP / actual positives. Specificity = TN / actual negatives.
- F1 is the harmonic mean of precision and recall; it is high only when both are.
- On imbalanced data, accuracy can be high for a useless model. Check recall and precision of the rare class against the majority baseline.
- Pick the metric by the cost of errors: misses → recall; false alarms → precision.
- scikit-learn: `*_score(y_true, y_pred, pos_label=...)`; specificity = recall of the negative class.
