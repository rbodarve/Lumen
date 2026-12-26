---
id: w17-06-validation-learning-curves-nested
title: "Finding the sweet spot with cross-validation: validation curves, learning curves and nested CV"
week: 17
order: 6
minutes: 40
objectives:
  - draw a validation curve for tree depth and read underfitting, overfitting and the sweet spot from it
  - read a learning curve to decide whether more data or a different model would help
  - tune with GridSearchCV and explain why its best score is not a final estimate
  - estimate the performance of a whole tuning procedure with nested cross-validation
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Bias and Variance.pdf (overfitting, finding the sweet spot)"}
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Cross Validation/Cross_Validation.ipynb (cross_val_score)"}
verified: false
---
# Finding the sweet spot with cross-validation: validation curves, learning curves and nested CV

Lesson 4 placed models on a complexity scale and named the sweet spot between underfitting and overfitting. Lesson 5 gave a reliable
way to score a model. This lesson joins them: cross-validation is how you *find* the sweet spot on real data, where you cannot
simulate bias and variance.

All examples use scikit-learn's breast-cancer data (569 tumours, 30 features) and a decision tree, with
`StratifiedKFold(5, shuffle=True, random_state=0)`.

## The validation curve

Score each tree depth with 5-fold cross-validation and keep both the training score and the validation score:

| max_depth | train | validation |
|--:|--:|--:|
| 1 | 0.927 | 0.896 |
| 2 | 0.950 | 0.917 |
| 3 | 0.975 | 0.930 |
| 4 | 0.983 | 0.926 |
| 5 | 0.993 | **0.938** |
| 6 | 0.996 | 0.926 |
| 8, 10, unlimited | 1.000 | 0.926 |

Read it like the deck's picture:

- **Left (depth 1–2): underfitting.** Both scores are low and close together: high bias.
- **Right (depth 8+): overfitting.** Training is perfect, validation drops back, and the gap is 7.4 points: high variance.
- **Sweet spot: depth 3–5.** Validation peaks at depth 5 here.

Do not read too much into the exact peak. Depths 3 to 8 all score between 0.926 and 0.938: a gap of one or two misclassified tumours
in a fold of about 114 rows. The scores also vary by 0.02 to 0.03 from fold to fold. With different folds the winner can move. The next section shows it moving to depth 4.

`sklearn.model_selection.validation_curve` builds the same table in one call.

## The learning curve

A learning curve fixes the model and varies the amount of training data. With training sizes of 45, 113, 227, 341 and 455 rows:

| training rows | full tree: train / validation | depth-1 stump: train / validation |
|--:|:--|:--|
| 45 | 1.000 / 0.810 | 0.951 / 0.865 |
| 113 | 1.000 / 0.884 | 0.920 / 0.893 |
| 227 | 1.000 / 0.912 | 0.927 / 0.898 |
| 341 | 1.000 / 0.907 | 0.925 / 0.905 |
| 455 | 1.000 / 0.926 | 0.927 / 0.896 |

The two shapes mean different things:

```
full tree (high variance)        stump (high bias)
train  ────────────── 1.00       train ───────────── 0.93
          gap shrinks                     curves meet
valid  ___/‾‾‾‾‾‾‾‾‾ 0.93        valid ___/‾‾‾‾‾‾‾‾ 0.90
       more rows →                       more rows →
```

- **Full tree:** a large gap that shrinks as rows are added (0.81 → 0.93). More data would probably still help, and so would
  anything that lowers variance: pruning, or a forest (lessons 1–3).
- **Stump:** the curves meet near 0.90–0.93 and stop moving. More data will not help; the model is too simple. Only a more flexible
  model will.

`sklearn.model_selection.learning_curve` returns the sizes and both score arrays.

## Tuning with GridSearchCV

`GridSearchCV` automates the validation curve: it cross-validates every setting in a grid, picks the best and refits it on all the
data it was given.

```python
from sklearn.model_selection import GridSearchCV, StratifiedKFold
grid = GridSearchCV(DecisionTreeClassifier(random_state=0),
                    {"max_depth": [1, 2, 3, 4, 5, 6, 8, None]},
                    cv=StratifiedKFold(5, shuffle=True, random_state=1))
grid.fit(X, y)
# best_params_ {'max_depth': 4}, best_score_ 0.930
```

With these folds the best depth is 4, not 5. That is the noise from the last section.

`best_score_` is the highest of eight cross-validated scores. Choosing the maximum of several noisy numbers tends to pick one that
got lucky, so in general `best_score_` is an **optimistic** estimate of how the tuned model will do on new data. The more settings
you try, the larger this bias can be.

## Nested cross-validation

To estimate how good the *whole procedure* is (tune, then refit), put the grid search inside another cross-validation:

```python
outer = cross_val_score(grid, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=2))
# 0.939 ± 0.018
```

```
outer fold 1:  [TEST] [ ---------- train ---------- ]
                            └ inner 5-fold grid search picks max_depth,
                              refits on the outer training part,
                              scores once on the outer TEST
outer fold 2..5: the same, with the next block as TEST
```

Each outer test fold is never seen by the inner search, so the outer mean is an honest estimate. Here the nested estimate
(0.939 ± 0.018) and `best_score_` (0.930) are close, and nested is even slightly higher. With eight settings that differ by about a
point, there was little room for selection bias. With large grids, many models or small data, the gap can be much larger, and only the
nested number can be trusted.

Nested CV runs 5 × 5 × 8 = 200 fits plus refits here. It is a way to *report* a procedure, not to choose the final setting: for the
final model, run the grid search once on all the training data.

## The full workflow

1. Hold out a test set once, at the start (stratified, shuffled).
2. On the training part, tune with `GridSearchCV` (preprocessing inside a `Pipeline`).
3. Use validation and learning curves to see whether you are underfitting or overfitting.
4. Optionally, report nested CV for the procedure.
5. Score the final refitted model on the test set once. Do not tune again after looking.

## Common mistakes

- Reporting `best_score_` as the expected accuracy on new data.
- Treating a 0.5-point win in a validation curve as meaningful when the fold-to-fold spread is larger.
- Reading only the validation curve. The train/validation gap tells you which direction to move.
