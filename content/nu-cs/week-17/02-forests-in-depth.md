---
id: w17-02-forests-in-depth
title: "Forests in depth: overfitting trees, bagging and forest regression"
week: 17
order: 2
minutes: 40
objectives:
  - show how a single tree overfits four overlapping blobs and how two trees on different halves disagree
  - compare a tree, bagged trees and a random forest by cross-validation
  - fit a random forest regressor to a two-frequency signal and measure its error against the true curve
  - explain why forests, like trees, cannot extrapolate
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/Random_Forests_In_Depth.ipynb (motivating random forests, creating a decision tree, decision trees and overfitting, ensembles of estimators, random forest regression)"}
verified: false
---
# Forests in depth: overfitting trees, bagging and forest regression

The course's "In Depth: Decision Trees and Random Forests" notebook (from Jake VanderPlas's *Python Data Science Handbook*) makes the
case for forests with pictures. Three of its figures are web images, and its two interactive plots need a helper file (`helpers_05_08`)
from an online appendix. Its first cell also fails today: Matplotlib 3.8 removed the style name `seaborn-whitegrid`
(use `seaborn-v0_8-whitegrid`). This lesson replaces the pictures with numbers you can reproduce.

## One tree on four blobs

The notebook makes 300 points in four overlapping clusters:

```python
from sklearn.datasets import make_blobs
from sklearn.tree import DecisionTreeClassifier

X, y = make_blobs(n_samples=300, centers=4, random_state=0, cluster_std=1.0)
tree = DecisionTreeClassifier(random_state=0).fit(X, y)
print(tree.get_depth(), tree.get_n_leaves(), tree.score(X, y))   # 9 24 1.0
```

The tree grows to depth 9 with 24 leaves and classifies every training point correctly. Where the blobs overlap, that perfection is
bought with thin slivers of territory around single points: the notebook's plots show odd stripes and boxes that no sensible boundary
would draw.

## Two trees, two opinions

The notebook's sharpest demonstration trains two trees on different halves of the data and shows that their boundaries disagree.
Measured on 5 000 random points spread over the plot area:

| models | share of points where the two disagree |
|:--|--:|
| tree on the first 150 points vs tree on the last 150 | **12.0%** |
| forest (100 trees) on the first half vs forest on the second half | **6.4%** |

Where the two trees agree, they are probably right; where they disagree, at least one is fitting noise. That disagreement *is* the
variance of lesson 4, made visible. The forests halve it.

## Tree, bagging, forest

The notebook then builds an ensemble in two ways:

```python
from sklearn.ensemble import BaggingClassifier, RandomForestClassifier

bag = BaggingClassifier(DecisionTreeClassifier(), n_estimators=100, max_samples=0.8, random_state=1)
forest = RandomForestClassifier(n_estimators=100, random_state=0)
```

`max_samples=0.8` gives each tree 240 draws from the 300 rows. The draws are with replacement by default, so a tree sees only about 55%
of the distinct rows, not the 80% that the notebook's text suggests. The notebook also says that in a random forest all the data
contributes to every tree. scikit-learn's default forest bootstraps too, so each tree misses about 37% of the rows. Five-fold stratified cross-validation on the blobs:

| model | accuracy |
|:--|:--|
| one decision tree | 0.893 ± 0.023 |
| bagging, 100 trees | 0.923 ± 0.023 |
| random forest, 100 trees | 0.920 ± 0.027 |

Both ensembles gain about 3 points over the single tree. Bagging and the forest tie here: with only two features, the forest's random
feature subset (⌊√2⌋ = 1 feature per split) has little room to decorrelate the trees further. Feature sampling pays off when there are
many features, as on the digits in lesson 3.

## Forest regression

Forests also regress: each tree predicts a number, and the forest averages them. The notebook's signal mixes a slow and a fast
oscillation with noise:

```python
import numpy as np
rng = np.random.RandomState(42)
x = 10 * rng.rand(200)
y = np.sin(0.5 * x) + np.sin(5 * x) + 0.3 * rng.randn(200)
```

Compare the fitted curves with the true curve, sin(0.5x) + sin(5x), at 1 000 points:

| model | RMSE vs the true curve | training RMSE |
|:--|--:|--:|
| one regression tree | 0.305 | 0.000 |
| random forest, 200 trees | **0.210** | 0.133 |

The single tree reproduces every training point (training error 0) and so copies the noise; its error against the truth is about the
size of the noise itself (σ = 0.3). The forest's average smooths the noise away without being told the formula. The notebook makes the
point that the forest found the fast and slow waves with no model of either.

## No extrapolation

The training inputs run from 0 to 10. At x = 12 the true curve is −0.584; the forest predicts −2.079, simply repeating values from its
right-hand edge. Every tree is a step function (week 16), and an average of step functions is still flat beyond the data. For
predictions outside the training range, a model with a functional form (a linear or polynomial model) is the safer choice.

## The notebook's summary, checked

- **Fast**: trees are independent, so they train in parallel (`n_jobs=-1`).
- **Probabilistic**: the vote shares give `predict_proba`.
- **Non-parametric**: no assumption about the shape of the boundary.
- **Less interpretable**: 100 trees cannot be read like one. Lesson 3 looks at feature importances, with care.

## Common mistakes

- Writing your own boundary-plotting function, as the notebook does with `visualize_classifier`.
  `DecisionBoundaryDisplay.from_estimator` from `sklearn.inspection` does it in one line.
- Expecting feature sampling to help with two features.
- Using a forest to forecast beyond the range of the training data.
