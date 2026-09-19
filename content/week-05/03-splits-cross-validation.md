---
id: w05-03-splits-cross-validation
title: "Train, validation and test sets; cross-validation"
week: 5
order: 3
minutes: 50
objectives:
  - explain why a model must be judged on data it never trained on
  - give the jobs of the training, validation and test sets, and make all three
  - use k-fold cross-validation to get a steadier score and to choose hyperparameters
  - recognise data leakage (preprocessing, duplicates, time, groups) and avoid it
  - apply the same discipline to evaluating prompts and LLM systems
sources:
  - {id: python-data-science-handbook, scope: "Notebook 5.03: Hyperparameters and Model Validation (holdout sets, cross-validation, the validation curve)"}
  - {id: dlai-mly, scope: "Chapters on setting up development and test sets (after you download the PDF)"}
verified: false
---
# Train, validation and test sets; cross-validation

The single most important habit in machine learning: **never judge a model on the data it learned from.**
This lesson shows why, and how to split data so your scores are honest.

## Why you need unseen data

A 1-nearest-neighbour classifier on the digits data (from lesson 2's split):

```python
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

X, y = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)
m = KNeighborsClassifier(n_neighbors=1).fit(X_train, y_train)
m.score(X_train, y_train)     # 1.0: every training point's nearest neighbour is itself
m.score(X_test, y_test)       # 0.982
```

Training accuracy of 1.0 tells you nothing; the model could simply be memorising. The test score is the
estimate of how it will do on new data, which is what you actually care about.

`train_test_split` shuffles and splits. `random_state` makes it repeatable, and `stratify=y` keeps the class
proportions the same in both parts (important for rare classes).

## Three sets, three jobs

As soon as you *choose* anything using a score (which model, which k, which features, which prompt),
that score is no longer an unbiased estimate: you picked the option that happened to do best on that
particular data. So use three sets:

| Set | Job | Typical share |
|---|---|---|
| **Training** | fit the model's parameters | 60-80% |
| **Validation** (dev) | compare models and hyperparameters; make decisions | 10-20% |
| **Test** | one final, honest estimate, after all decisions are made | 10-20% |

Look at the test score **once**, at the end. If you go back and tweak after seeing it, it has become a
second validation set and you need fresh test data for an honest number.

## Cross-validation

One validation split is noisy: different random splits of the digits data give k-NN (k=5) test scores
anywhere from 0.978 to 0.989. **k-fold cross-validation** uses the training data more fully:

1. Split the training data into $k$ equal **folds** (often 5).
2. For each fold: train on the other $k-1$ folds, score on this one.
3. Report the mean (and spread) of the $k$ scores.

Every example is used for validation exactly once, and the mean is steadier than a single split.

```python
from sklearn.model_selection import cross_val_score
scores = cross_val_score(KNeighborsClassifier(n_neighbors=5), X_train, y_train, cv=5)
scores.mean(), scores.std()       # ≈ 0.983, ≈ 0.003
```

The cost is training $k$ times. That's fine for small classic models and prohibitive for large neural
networks, which is why deep learning usually uses a single fixed validation set.

## Choosing hyperparameters

Run cross-validation for each candidate value and keep the best. `GridSearchCV` does exactly that, then
refits the winner on all the training data:

```python
from sklearn.model_selection import GridSearchCV
search = GridSearchCV(KNeighborsClassifier(), {"n_neighbors": [1, 3, 5, 7, 9, 15]}, cv=5)
search.fit(X_train, y_train)
search.best_params_, search.best_score_     # {'n_neighbors': 1}, ≈ 0.988 (cross-validated)
search.score(X_test, y_test)                # ≈ 0.982: the one final test number
```

The test score is a little lower than the best cross-validation score. That's typical: the winner of a
comparison is partly lucky, so its own score is optimistic.

## Data leakage

**Leakage** is any way information from the evaluation data sneaks into training. It makes scores look
great and then fail in production. The common forms:

- **Preprocessing before splitting.** Fitting a scaler (or a vocabulary, or feature selection) on *all* the data
  lets test statistics into training. Fix: put preprocessing in a Pipeline, and cross-validate the whole pipeline.
- **Duplicates.** The same (or nearly the same) example in both training and test. Common with scraped text.
- **Time.** Predicting the future from the past, but splitting randomly, so the model trains on the future.
  Fix: split by time (`TimeSeriesSplit`): train on earlier data, test on later data.
- **Groups.** Several rows from the same patient, user or document, split across sets. The model learns
  the person, not the pattern. Fix: `GroupKFold` keeps each group on one side.
- **Target leakage.** A feature that's only known after the outcome (e.g. "refund issued" when predicting complaints).

## The same rules for LLM systems

When you iterate on a prompt or a RAG pipeline (weeks 9-11), your set of test questions plays the
validation role. Tweak the prompt fifty times against the same 30 questions and you'll overfit to them:
the prompt gets better *on those 30*. Keep a separate held-out set that you run rarely, and add fresh
real-world examples over time. The words change (evals, golden sets) but the discipline is exactly this lesson's.

## Summary

- Training scores can't tell learning from memorising; always score on unseen data.
- Training set fits, validation set decides, test set reports once at the end.
- `train_test_split(..., stratify=y, random_state=...)` for splits; k-fold CV for a steadier score.
- `GridSearchCV` = cross-validation over hyperparameter values, then a refit of the winner.
- Leakage: preprocessing outside the pipeline, duplicates, random splits of time-ordered or grouped data, and features known only afterwards.
- Iterating on prompts against a fixed question set overfits too; keep a held-out set.

**Read next:** PDSH notebook 5.03 (through the validation curve); *Machine Learning Yearning*'s dev/test chapters once the PDF is downloaded.
