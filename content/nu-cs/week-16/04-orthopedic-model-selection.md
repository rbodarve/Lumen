---
id: w16-04-orthopedic-model-selection
title: "Choosing a model on the orthopedic data without fooling yourself"
week: 16
order: 4
minutes: 40
objectives:
  - rerun the course's six-model comparison on column_2C_weka.csv and compare it with the notebook's commentary
  - explain why tuning k on the test set inflates the reported score
  - measure how much a single tree's score depends on its random seed
  - rank models by repeated cross-validation and select hyperparameters inside the training data only
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/comparing_different_classification_algorithms.ipynb (data preprocessing, splitting data, KNN, logistic regression, SVM, naive Bayes, decision tree, random forest, comparing scores)"}
verified: false
---
# Choosing a model on the orthopedic data without fooling yourself

The course's second comparison notebook uses one dataset: `column_2C_weka.csv`, six biomechanical measurements of the spine and
pelvis for 310 patients, each labelled Normal or Abnormal. It trains six classifiers and ends with a league table that crowns the
random forest. This lesson reruns it and asks how much of that table survives a fair test.

## The data and the split

- 310 rows: 210 Abnormal, 100 Normal. The notebook encodes Normal as 1 and Abnormal as 0.
- Six numeric features: pelvic incidence, pelvic tilt, lumbar lordosis angle, sacral slope, pelvic radius and degree of
  spondylolisthesis.
- One split: `train_test_split(x, y, random_state=1, test_size=0.3)`, which leaves **93 test rows**. Predicting "Abnormal" for
  everyone scores 0.710 on them.

One test row is worth 1.1 percentage points.

## The notebook's table and a rerun

The notebook's markdown commentary reports these scores. The outputs saved under its own code cells say something else, and a rerun on
the course's CSV with scikit-learn 1.7 confirms the outputs. (The notebook downloads the CSV from the course's GitHub page. Lumen does
not include it.)

| model | notebook's text | saved output and rerun |
|:--|--:|--:|
| KNN (k = 22) | 81% | 0.871 |
| Logistic regression | 74% | 0.871 |
| SVM | 80% | 0.849 |
| Naive Bayes | 81% | 0.817 |
| Decision tree | 78% | 0.785 |
| Random forest (50 trees) | 87% | 0.871 |

Only naive Bayes, the tree and the forest match. The text was probably written for an earlier run and never updated. Its final ranking
puts logistic regression last, while the output just above that ranking puts it in a three-way tie for first with KNN and the forest.
Numbers written in prose go stale, so trust the output, and re-run the code to know what it does today. A rerun from top to bottom also
stops early: the cells call `plot_confusionMatrix`, which the notebook never defines.

## Tuning on the test set

For KNN the notebook says: "I've tried more than 50 values. 22 is the best value." Each value was scored on the **test set**. Doing the
same search over k = 1…50 today picks k = 18, with test accuracy 0.882.

That 0.882 is not an honest estimate. Choosing the best of 50 scores on the same 93 rows picks the value that happened to fit those
rows best, noise included. The test set has become part of training. An honest procedure chooses k on the training data with
cross-validation, and only then touches the test set once:

```python
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier

# x_train, y_train, x_test, y_test: the notebook's split
search = GridSearchCV(KNeighborsClassifier(), {"n_neighbors": range(1, 51)}, cv=5).fit(x_train, y_train)
print(search.best_params_, search.score(x_test, y_test))
```

On this split the honest search picks k = 12, with a cross-validated accuracy of 0.853 and a test accuracy of **0.849**. That is
lower than the 0.882 from searching on the test set, and it is the number you can trust.

## A single tree is a lottery ticket

The notebook fixes `DecisionTreeClassifier(random_state=1)`. A tree's seed matters because, when several splits tie, the seed picks
one. Over seeds 0–19, the same tree on the same split scores between **0.753 and 0.796**: a 4-point range from the seed alone, larger
than several gaps in the league table.

The forest is not immune. Over seeds 0–19 with 50 trees, it scores between **0.806 and 0.871** on this split. The notebook's
`random_state=1` gives 0.871, the top of that range. The forest's "win" needed a lucky seed.

## Ranking by cross-validation

Ten-fold stratified cross-validation on all 310 rows (`shuffle=True, random_state=0`; tree and forest use `random_state=1`), with
scaling where it belongs:

| model | mean ± std |
|:--|:--|
| KNN (k = 22), raw features | 0.855 ± 0.044 |
| SVM, scaled | 0.855 ± 0.056 |
| Logistic regression, scaled | 0.852 ± 0.033 |
| KNN (k = 22), scaled | 0.819 ± 0.060 |
| Random forest (50 trees) | 0.813 ± 0.054 |
| Decision tree | 0.784 ± 0.065 |
| Naive Bayes | 0.781 ± 0.069 |

The forest falls from first place to fifth. KNN, SVM and logistic regression share the top within a fraction of their spread; nothing
here is a clear winner.

Even this table depends on how the rows are shuffled into folds. Repeat it with fold seeds 1 and 2, and the forest scores 0.832 and
0.848: fourth place both times, close behind the leaders. Raw KNN stays at 0.845 to 0.855 and logistic regression at 0.852. So repeat the
cross-validation with several shuffles (`RepeatedStratifiedKFold`) before you rank models that are this close.

Scaling *hurts* KNN on this dataset (0.855 → 0.819): degree of spondylolisthesis has by far the widest spread
(standard deviation 37.6, against 10–19 for the others), so in raw units it dominates the distance. It is also the most useful single
feature: KNN on it alone scores 0.774, against 0.64–0.70 for each of the others. Here the accident of units helps. Scaling is a default, not a law; cross-validation decides.

## What to report

1. The baseline (0.710 here), so readers know what "no model" scores.
2. Cross-validated mean ± spread for each candidate, on the same folds.
3. Hyperparameters chosen inside the training folds.
4. One final test score for the chosen model only.

## Common mistakes

- Trying many settings on the test set and reporting the best.
- Treating a seed-dependent score as a property of the algorithm.
- Copying a notebook's written conclusions without re-running its code.
