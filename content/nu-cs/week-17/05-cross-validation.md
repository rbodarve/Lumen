---
id: w17-05-cross-validation
title: "Cross-validation: using every block for testing, and the sorted-data trap"
week: 17
order: 5
minutes: 40
objectives:
  - explain why one train/test split gives a noisy score and how k-fold cross-validation fixes it
  - run cross_val_score and cross_validate and report a mean with its spread
  - explain why unshuffled KFold fails on sorted data and why classifiers default to stratified folds
  - choose between k-fold, stratified k-fold and leave-one-out
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Cross Validation/Cross Validation.pdf (why we split a dataset, cross validation example, five-fold and two-fold)"}
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Cross Validation/Cross_Validation.ipynb (train_test_split, cross_val_score)"}
verified: false
---
# Cross-validation: using every block for testing, and the sorted-data trap

## Why one split is not enough

The deck starts from the usual 80/20 split. Training and testing on the same rows is useless: it measures memory, not generalisation.
But the deck then asks the real question: why the *last* 20% for testing? Why not the first 20%, or a block in the middle? A score
from one split depends on which rows happened to land in the test block.

The notebook shows this on iris. It holds out 40% with `random_state=0` (90 training rows, 60 test rows) and a linear SVM scores
**0.967**. Repeat the same split with 50 different seeds and the score ranges from **0.933 to 1.0**. Every one of those numbers is
"the test accuracy", and on 60 rows one extra mistake moves the score by 1.7 points.

## k-fold cross-validation

Cross-validation stops choosing. It cuts the data into k blocks (folds), and runs k rounds. In each round one fold is the test set and
the other k − 1 folds train a fresh model. The k scores are then summarised, usually by their mean and standard deviation.

```
5-fold:   round 1  [TEST][train][train][train][train]
          round 2  [train][TEST][train][train][train]
          round 3  [train][train][TEST][train][train]
          round 4  [train][train][train][TEST][train]
          round 5  [train][train][train][train][TEST]
```

Every row is tested exactly once and trains the model in the other k − 1 rounds. The deck's fruit example uses five blocks of the
fruit table; its illustrative round accuracies of 95, 100, 90, 90 and 100% average to **95%**. (They are invented numbers: with two test fruits per round, only 0, 50 or 100% is possible.) The deck notes that there is no rule for
k: two blocks give two-fold cross-validation. In practice 5 or 10 are the usual choices.

The notebook's call:

```python
from sklearn.model_selection import cross_val_score
scores = cross_val_score(svm.SVC(kernel="linear", C=1), X, y, cv=5)
# [0.967 1.    0.967 0.967 1.   ]  mean 0.98, std 0.02
```

Report it as **0.98 ± 0.02**. The spread is part of the answer: it tells you how much the score would move with different data.

The notebook passes `random_state=42` to `SVC`. That does nothing here: `SVC` uses its random state only when
`probability=True`. Setting seeds where they have no effect gives false confidence that a result is reproducible.

## The sorted-data trap

Iris is stored sorted by class: 50 setosa, then 50 versicolor, then 50 virginica. Now cut it into folds **in order**, with no shuffling:

| splitter | fold scores | mean |
|:--|:--|--:|
| `KFold(5)` (in order) | 1, 1, 0.867, 1, 0.867 | 0.947 |
| `KFold(3)` (in order) | 0, 0, 0 | **0.000** |
| `KFold(5, shuffle=True, random_state=0)` | 1, 0.967, 1, 1, 0.933 | 0.98 |
| `cv=5` (stratified, the default for classifiers) | 0.967, 1, 0.967, 0.967, 1 | 0.98 |

With three ordered folds, each test fold is one whole class that the model never saw in training. It cannot predict a class it was
never shown, so every prediction is wrong. With five ordered folds, the damage is smaller but still real: 0.947 instead of 0.98.

The deck's own two-fold example falls into this trap. Its table is sorted too: rows 0–3 are cherries. Train on the first five fruits
and the model never sees an orange. Train on the last five and it never sees a cherry. A linear SVM scores 0.6 and 0.2 on the two
halves.

`cv=5` was safe because, for a classifier, scikit-learn turns an integer `cv` into **StratifiedKFold**: each fold keeps the class
proportions of the whole set (here 10 rows of each class per fold). For a regressor the same integer means plain `KFold`
without shuffling, so sorted regression data (for example, rows ordered by date or by price) needs `shuffle=True` or a time-aware
splitter.

## Leave-one-out

Take k = n: each round tests a single row. On iris that is 150 fits, and the mean is again **0.98**. Leave-one-out uses the most
training data per round, but it is expensive on large data and each round's score is 0 or 1, so the spread is not informative. Use it for
small datasets only.

## More than one metric: cross_validate

```python
from sklearn.model_selection import cross_validate
r = cross_validate(clf, X, y, cv=5, scoring=["accuracy", "f1_macro"], return_train_score=True)
```

On iris: test accuracy 0.98, test macro-F1 0.98, train accuracy 0.982. Train and test scores that are close mean the linear SVM is not
overfitting. A large gap would point to high variance (lesson 4).

## Common mistakes

- Reporting one split's score as "the accuracy" with no spread.
- Using `KFold` without `shuffle=True` on data sorted by label, date or any feature.
- Fitting a scaler or encoder on all the data before cross-validating. Put preprocessing in a `Pipeline` so each round fits it on
  that round's training folds only (week 6).
- Using cross-validation scores to pick a model and then reporting the same scores as the final estimate (lesson 6).
