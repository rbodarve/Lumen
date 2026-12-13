---
id: w05-05-metrics
title: "Metrics: judging a model"
week: 5
order: 5
minutes: 50
objectives:
  - build a confusion matrix and compute accuracy, precision, recall and F1 from it
  - explain why accuracy misleads on imbalanced data
  - move the decision threshold to trade precision against recall, and read ROC-AUC
  - compute MAE, RMSE and R² for regression, and know when each fits
  - choose a metric from the cost of each kind of mistake
sources:
  - {id: python-data-science-handbook, scope: "Notebooks 5.02-5.03 (accuracy_score, confusion matrix) and 5.05 Naive Bayes (confusion matrix example)"}
  - {id: eyan-testing-ml, scope: "Evaluation as part of testing an ML system"}
verified: true
---
# Metrics: judging a model

"Is the model good?" has no answer until you say **good at what**. A metric turns that question into a
number, and choosing the right metric matters as much as choosing the model. The same thinking will
carry over directly to LLM evaluation in week 11.

## The confusion matrix

For a binary classifier (positive = the thing you're looking for, say fraud), every prediction lands in
one of four cells:

| | predicted positive | predicted negative |
|---|---|---|
| **actually positive** | true positive (TP) | false negative (FN): missed |
| **actually negative** | false positive (FP): false alarm | true negative (TN) |

Example: 1,000 transactions, 60 fraudulent. A model flags 50; 40 of those are fraud.
TP = 40, FP = 10, FN = 20, TN = 930.

```python
from sklearn.metrics import confusion_matrix
confusion_matrix(y_true, y_pred)
# [[930  10]      rows: actual 0, 1   (scikit-learn puts the negative class first)
#  [ 20  40]]     cols: predicted 0, 1
```

## Accuracy, precision, recall, F1

| Metric | Formula | Question it answers | Example |
|---|---|---|---|
| **Accuracy** | $\frac{TP + TN}{\text{all}}$ | how often is it right? | 970/1000 = 0.97 |
| **Precision** | $\frac{TP}{TP + FP}$ | when it says "fraud", how often is it fraud? | 40/50 = 0.80 |
| **Recall** (sensitivity) | $\frac{TP}{TP + FN}$ | of all real fraud, how much does it catch? | 40/60 = 0.67 |
| **F1** | $\frac{2PR}{P + R}$ | one number balancing both (harmonic mean) | 0.73 |

**Accuracy misleads on imbalanced data.** Predicting "not fraud" for everything scores 940/1000 = 0.94,
so the model's 0.97 is much less impressive than it sounds, and it misses a third of all fraud. Whenever
one class is rare, look at precision and recall (and compare with the lesson 1 baseline).

`sklearn.metrics` has `accuracy_score`, `precision_score`, `recall_score`, `f1_score` and
`classification_report` (all of them per class, in one table).

For **multi-class** problems, precision and recall are computed per class and then averaged:
`average="macro"` weights every class equally (rare classes count as much as common ones), and
`average="micro"` pools all decisions (for single-label problems, that equals accuracy).

## Thresholds: trading precision for recall

Most classifiers output a score or probability (`predict_proba`), and for two classes `predict` just applies a
threshold of 0.5. You can choose a different one:

- **Lower threshold:** flag more cases, so recall rises and precision usually falls (more false alarms).
- **Higher threshold:** flag fewer, surer cases, so precision rises and recall falls.

Which way to lean depends on the **cost of each mistake**:

- Cancer screening or fraud detection: a miss is expensive, so favour recall and let humans review the extra alarms.
- An automatic action with no human check (auto-blocking an account, auto-sending a reply): a false alarm is
  expensive, so favour precision.

The **precision-recall curve** shows every trade-off at once. The **ROC curve** plots recall (true positive rate)
against the false positive rate across thresholds, and its **area under the curve (ROC-AUC)** summarises
ranking quality: 1.0 means every positive scores above every negative, 0.5 is random guessing. AUC doesn't
depend on the threshold, which makes it good for comparing models, but you still have to pick a
threshold to deploy.

## Regression metrics

For true values $y = [3, 5, 2, 8]$ and predictions $\hat{y} = [2.5, 5, 4, 7]$:

| Metric | Formula | Example | Notes |
|---|---|---|---|
| **MAE** | $\frac{1}{n}\sum \lvert y_i - \hat{y}_i \rvert$ | 0.875 | in the target's units; robust to outliers |
| **RMSE** | $\sqrt{\frac{1}{n}\sum (y_i - \hat{y}_i)^2}$ | 1.146 | same units; punishes large errors more |
| **R²** | $1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ | 0.75 | share of variance explained; 1 is perfect, 0 = predicting the mean |

Use MAE when every unit of error costs the same, RMSE when big misses are disproportionately bad, and R²
when you want a score without units. R² can be negative: a model worse than always predicting the mean. Be careful when you
compare R² between datasets: it depends on how spread out the target is, so the same size of error can give very different values.

## Choosing a metric

1. Write down what each kind of mistake costs in the real application.
2. Pick one **primary metric** that reflects those costs (e.g. recall at a precision of at least 0.9), plus a
   few **guardrail metrics** that mustn't get worse (latency, cost, accuracy on an important subgroup).
3. Always report the baseline's score on the same metric and the same data.
4. Look at the mistakes themselves (**error analysis**), not only the number: 20 misclassified examples
   often reveal a labelling problem or a missing feature faster than any metric.

For LLM systems (weeks 11-12), the same ideas return: a guardrail classifier has precision and recall; an
"LLM-as-judge" is a classifier whose agreement with human labels you measure with a confusion matrix; and
error analysis of real failures is the most valuable evaluation step of all.

## Summary

- Confusion matrix: TP, FP, FN, TN. Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 is their harmonic mean.
- Accuracy misleads when classes are imbalanced; compare with the majority baseline.
- The threshold trades precision against recall; pick it from the cost of each mistake. ROC-AUC measures ranking quality regardless of threshold.
- Regression: MAE (robust), RMSE (punishes big errors), R² (variance explained).
- One primary metric, a few guardrails, a baseline, and error analysis.

**Read next:** PDSH notebooks 5.02-5.03 and 5.05 (confusion matrix examples); Eugene Yan's "How to Test Machine Learning Code and Systems".
