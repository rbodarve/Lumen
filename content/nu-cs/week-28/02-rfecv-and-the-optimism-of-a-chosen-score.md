---
id: w28-02-rfecv-and-the-optimism-of-a-chosen-score
title: "RFECV: choosing the number of features, and the optimism of a chosen score"
week: 28
order: 2
minutes: 45
objectives:
  - describe how RFECV ranks features by coefficient size and picks a count by cross-validation
  - explain why coefficient-based ranking needs features on comparable scales
  - apply the one-standard-error rule to a plateau of near-equal scores
  - estimate a pipeline's real accuracy with nested cross-validation
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/2 - Feature Selection/implementation/Recursive_Feature_Elimination_with_Cross_Validation.ipynb (breast cancer data, RFECV with RidgeClassifier, StratifiedKFold(5), min_features_to_select=5, cv_results_ plot with error bars)"}
verified: false
---
# RFECV: choosing the number of features, and the optimism of a chosen score

Recursive feature elimination (RFE, week 24) fits a model, drops the feature with the smallest weight, and repeats. **RFECV** adds the missing decision: how many features to keep. For every count from 30 down to `min_features_to_select`, it runs cross-validation and keeps the count with the best mean score. This notebook, adapted from a scikit-learn gallery example, runs it on the breast cancer data (569 tumours, 30 measurements) with a ridge classifier.

## What the notebook finds

With the raw features, RFECV keeps **28** of 30 features, with a best mean CV accuracy of **0.954**. The plot of mean accuracy against the number of features is flat over a wide range, with error bars that overlap. The notebook's closing text speaks of "correlated features" and a plateau of 28 to 30; that text came from the gallery example's synthetic data, but the breast cancer data show the same kind of plateau, because many of its 30 measurements are near copies of each other (radius, perimeter and area, for example).

## Ranking by weight needs comparable scales

RFE removes the feature with the smallest absolute coefficient. A coefficient's size depends on the feature's units. The breast cancer features range from 0 (some concavity values) to over 4000 (worst area). A feature measured in large numbers gets a small coefficient for the same effect, and may be dropped first for that reason alone.

So scale before ranking. With standardised features, the same RFECV also keeps 28 features, and its best mean accuracy rises to **0.961**. The ranking can differ even when the final count is the same.

## A plateau calls for the one-standard-error rule

When many counts score about the same, the single highest mean is partly luck. The **one-standard-error rule** picks the smallest model whose mean score is within one standard error of the best. The standard error is the standard deviation across folds divided by √(number of folds). On the raw-feature run, that rule keeps **22** features instead of 28, with no real loss. Simpler models are cheaper to explain, compute and maintain.

## The best score is optimistic

The 0.954 is the **maximum** over 26 candidate counts, each scored on the same five folds. Picking the maximum of several noisy estimates gives a number that is biased upward. It is a selection score, not a test score.

To estimate how well "RFECV, then predict" works on new data, put the whole procedure inside an **outer** cross-validation. Each outer fold runs its own RFECV on its training part and is scored on rows that RFECV never saw:

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import RFECV
from sklearn.linear_model import RidgeClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score

inner = StratifiedKFold(5)
outer = StratifiedKFold(5, shuffle=True, random_state=1)
pipe = make_pipeline(StandardScaler(), RFECV(RidgeClassifier(), cv=inner, min_features_to_select=5))
print(cross_val_score(pipe, X, y, cv=outer).mean())
```

This **nested** estimate is 0.956, a little below the inner best of 0.961. Here the optimism is small because the data are easy and the model is stable. With fewer rows or a more flexible model, the gap can be much larger, and only the nested number tells you.

## Two small points

- The notebook passes `n_jobs=2`. That runs folds in parallel; it changes speed only, not results.
- `RidgeClassifier` treats the 0/1 labels as regression targets of −1 and +1 and fits a ridge regression. Its coefficients are a fair ranking signal once features are scaled.
