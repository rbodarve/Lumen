---
id: w07-02-testing-methodology
title: "Testing methodology: leave-one-out and repeated random subsampling"
week: 7
order: 2
minutes: 40
objectives:
  - explain why a single train/test split gives an unreliable estimate
  - implement leave-one-out evaluation and repeated random subsampling
  - compare the two methods on cost and variance, and report a mean with its spread
  - relate the methods to scikit-learn's LeaveOneOut, ShuffleSplit and cross_val_score
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/MIT Slides/Classification.pdf (6.0002 lecture 13: the Titanic data, is accuracy enough, other metrics, testing methodology matters: leave-one-out, repeated random subsampling)"}
verified: false
---
# Testing methodology: leave-one-out and repeated random subsampling

Lesson w06-06 showed that the "best" k jumps around when the random split changes. The MIT lecture on classification makes
the general point: *testing methodology matters*. One split is one roll of the dice. This lesson covers two ways to roll many times
and average.

## The case study

The lecture predicts survival on the **Titanic** from cabin class, age and sex, with about 1 000 passengers. The data is
**imbalanced**: about 60% of passengers died, so "everyone died" already scores around 60% accuracy. The lecture therefore reports
sensitivity (recall), specificity and positive predictive value (precision), not only accuracy (lesson w06-04). The question of this
lesson is different: *how* should the test examples be chosen?

## Leave-one-out (LOO)

For a dataset of n examples, train n times. Each time, hold out **one** example, train on the other n − 1, and test on the one.
Then average the n results:

```
 round 1:  [test] train train train … train
 round 2:  train [test] train train … train
 …
 round n:  train train train train … [test]
```

- Every example is tested exactly once, and each model trains on almost all the data.
- The result is **deterministic**: no randomness, so it gives the same number on every run.
- It costs **n** trainings. For KNN this is cheap, because training only stores the data. For a model that trains for hours it is
  impossible.

## Repeated random subsampling

Repeat many times: shuffle, split into training and test parts (for example 80/20), train, test. Then average.

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

accs = []
for seed in range(20):
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=seed, stratify=y)
    accs.append(KNeighborsClassifier(5).fit(X_tr, y_tr).score(X_te, y_te))
print(f"{np.mean(accs):.3f} ± {np.std(accs):.3f}")
```

- You choose the number of repetitions, so the cost is under your control.
- Some examples are tested several times and some never. With enough repetitions this evens out.
- Report the **mean and the standard deviation**. A spread of ±0.03 tells the reader that a difference of 0.01 between two models is
  noise.

## Which to use?

| | Leave-one-out | Repeated random subsampling |
|---|---|---|
| trainings | n | as many as you choose (e.g. 20-100) |
| randomness | none | yes: fix the seeds to make it reproducible |
| training-set size | n − 1 (almost all data) | e.g. 80% of the data |
| best for | small datasets and cheap models | larger datasets and expensive models |

Between the two lies **k-fold cross-validation**: split the data into k parts (folds), and test on each fold once while training on
the others. It is the usual default (k = 5 or 10), and this subject covers it with the additional topics. LOO is the extreme case with
k = n.

All three are built into scikit-learn:

```python
from sklearn.model_selection import cross_val_score, LeaveOneOut, ShuffleSplit
model = KNeighborsClassifier(5)
cross_val_score(model, X, y, cv=LeaveOneOut()).mean()
cross_val_score(model, X, y, cv=ShuffleSplit(n_splits=20, test_size=0.2, random_state=0)).mean()
cross_val_score(model, X, y, cv=5).mean()     # 5-fold (stratified for classifiers)
```

`cross_val_score` returns one score per split. With LOO, each score is 0 or 1, because each test set holds a single example.

## Using these methods without fooling yourself

These methods estimate how well a **procedure** (for example "KNN with k = 5 on scaled features") works. Use them to *compare*
procedures and to *choose* settings such as k. A final, untouched test set is still needed to report the chosen procedure's
performance honestly. Any preprocessing must be refitted inside each split. A Pipeline (lesson w06-06) passed to `cross_val_score`
does this for you.

## Summary

- One split is a noisy estimate. Average over many splits.
- Leave-one-out: n trainings, each tested on one held-out example; deterministic; expensive for slow models.
- Repeated random subsampling: many random train/test splits; report the mean ± standard deviation.
- k-fold cross-validation sits between them; LOO is k = n.
- `cross_val_score(model, X, y, cv=LeaveOneOut() | ShuffleSplit(...) | 5)`. Keep a final test set for the last report.
