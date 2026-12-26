---
id: w16-03-comparing-classifiers
title: "Five classifiers on three datasets: a fair comparison"
week: 16
order: 3
minutes: 40
objectives:
  - summarise the five classifiers of this unit in one line each
  - explain why one 80/20 split cannot rank models on small datasets
  - compare models with stratified cross-validation and report mean ± spread
  - show which models need feature scaling and which do not
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/comparing _differerent_classification_algorithms_on_different_datasets.ipynb (loading in datasets, comparing models, comparison on our 3 datasets)"}
verified: false
---
# Five classifiers on three datasets: a fair comparison

The course's "Scikit Learn Tutorial #5" notebook closes the classification unit by running five models on three datasets in one loop.
It is a good recap, and a good warning: its one-split scores say less than they seem to.

## The five models in one line each

| model | idea | week |
|:--|:--|--:|
| Logistic regression | linear score through a sigmoid, fitted by maximum likelihood | 11–12 |
| Gaussian Naive Bayes | Bayes' theorem with independent, normally distributed features | 13 |
| SVM (`SVC`, RBF kernel) | maximum-margin boundary in a kernel feature space | 14–15 |
| k-nearest neighbours | majority vote of the k closest training points | 6–7 |
| Decision tree | greedy axis-parallel splits that reduce impurity | 15–16 |

## The notebook's loop

The notebook reads iris, breast cancer and wine from the UCI repository's web addresses. Lumen works offline, so this lesson uses
the copies built into scikit-learn (`load_iris`, `load_breast_cancer`, `load_wine`). The wine data is the same. Iris is the
same except for two flowers, whose values scikit-learn corrected. The breast-cancer
file the notebook downloads is the **original** Wisconsin set (9 cell features, with "?" for missing values), while scikit-learn ships
the **diagnostic** set (30 features from images). So that row of results is not comparable with the notebook's.

For each dataset the notebook makes one split (`test_size=0.2, random_state=42`), fits each model with default settings, and prints
the test accuracy. Running that loop on scikit-learn's copies:

| dataset (test rows) | LR | NB | SVM | KNN | DT |
|:--|--:|--:|--:|--:|--:|
| iris (30) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| breast cancer (114) | 0.956 | 0.974 | 0.947 | 0.956 | 0.939 |
| wine (36) | 1.000 | 1.000 | 0.806 | 0.722 | 0.944 |

(Logistic regression needs `max_iter` raised from its default of 100 to converge on the unscaled breast-cancer and wine data; this
table uses 10 000.)

## Two loading bugs in the notebook

The notebook's own saved scores look different:

| dataset (test rows) | LR | NB | SVM | KNN | DT |
|:--|--:|--:|--:|--:|--:|
| breast cancer, original (140) | 0.893 | 0.921 | **0.679** | 0.986 | 0.950 |
| wine (36) | 0.917 | 0.944 | **0.583** | 0.833 | 0.944 |

Part of the gap comes from how the files were loaded.

**A fake number for missing values.** The original breast-cancer file has 16 "?" values. The notebook replaces them with −999999. Real
cell scores run from 1 to 10. The default `SVC` sets its kernel width from the variance of the whole table
(γ = 1 / (features · variance)). Sixteen huge values inflate that variance, γ shrinks to about 5 · 10⁻¹¹, and all points look alike to the kernel.
The SVM then predicts "benign" for all 140 test rows. Its 0.679 is exactly the majority-class baseline. With median imputation (week 12)
the same SVM scores 0.971. KNN hardly notices, because the distance between two complete rows is unchanged.

**A missing column name.** `wine.data` has 14 columns: the label and 13 features. The notebook lists only 13 names and forgets
`alcohol`. With `index_col=False`, pandas warns and drops the last column, which is `proline`. Every remaining feature also carries its
neighbour's name: the column called `malic_acid` holds alcohol. The models train on 12 mislabelled features, and no error stops them.
Read the ParserWarning, and compare `df.shape` with the dataset's description.

## What one split cannot tell you

On iris every model scores 100%. Thirty test flowers are too few to separate models that differ by a few percent. On wine, one test
bottle is 2.8 percentage points. Ranking models on such a split mostly ranks the luck of the split.

**Stratified k-fold cross-validation** uses every row for testing once and keeps the class balance in each fold. Five folds, shuffled
with a fixed seed:

| dataset | LR | NB | SVM | KNN | DT |
|:--|--:|--:|--:|--:|--:|
| iris | 0.960 ± 0.013 | 0.960 ± 0.013 | 0.953 ± 0.034 | 0.953 ± 0.016 | 0.933 ± 0.042 |
| breast cancer | 0.949 ± 0.020 | 0.939 ± 0.020 | 0.921 ± 0.031 | 0.932 ± 0.019 | 0.926 ± 0.022 |
| wine | 0.955 ± 0.013 | 0.972 ± 0.000 | 0.657 ± 0.023 | 0.663 ± 0.036 | 0.927 ± 0.051 |

The perfect iris scores become 93–96%. The ± values (standard deviation across folds) are often as large as the gaps between models.
On iris, no model is clearly better than the others.

## Who needs scaling?

The wine row stands out: SVM 0.657 and KNN 0.663, far below the rest. Wine's features have very different ranges (proline runs into
the hundreds and thousands; most others are small numbers), and both models work with distances. Put a `StandardScaler` in front of
each model inside a pipeline, and cross-validate again:

| dataset | LR | NB | SVM | KNN | DT |
|:--|--:|--:|--:|--:|--:|
| breast cancer, scaled | 0.979 | 0.930 | 0.977 | 0.965 | 0.926 |
| wine, scaled | 0.983 | 0.972 | 0.983 | 0.961 | 0.927 |

SVM on wine jumps from 0.657 to 0.983, and KNN from 0.663 to 0.961. Logistic regression gains too, because its regularisation penalty
treats all coefficients alike. The decision tree does not change at all: its splits are thresholds on one feature, so rescaling a
feature moves the threshold, not the split (lesson 6 shows the same for forests). Naive Bayes on wine is unchanged too; on breast
cancer it moves slightly, from 0.939 to 0.930, because scikit-learn adds a small term to every variance that depends on the largest one.

The notebook feeds raw features to all five models, so on wine its comparison is biased against SVM and KNN.

## The fair recipe

```python
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
for name, model in models:         # models: a list of (name, classifier) pairs
    scores = cross_val_score(make_pipeline(StandardScaler(), model), X, y, cv=cv)
    print(f"{name}: {scores.mean():.3f} ± {scores.std():.3f}")
```

1. Use the same folds for every model.
2. Put preprocessing inside the pipeline, so each fold's scaler sees only its training rows.
3. Report the spread, not only the mean.
4. Treat differences smaller than the spread as ties.

## Common mistakes

- Declaring a winner from one small test split.
- Comparing distance-based models on unscaled features.
- Marking missing values with a huge fake number.
- Ignoring a loading warning.
- Comparing results across "the same" dataset when the versions differ, as with the two breast-cancer sets.
