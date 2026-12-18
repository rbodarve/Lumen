---
id: w06-04-tree-ensembles
title: "Tree ensembles: random forests and boosting"
week: 6
order: 4
minutes: 45
objectives:
  - explain why a single tree is unstable
  - draw a bootstrap sample and say what share of the examples it contains
  - describe bagging, random forests and boosted trees
  - choose between tree ensembles and neural networks for a problem
sources:
  - {id: dlai-slides-mls, scope: "C2_W4.pdf p. 67-75 (tree ensembles, sampling with replacement, random forests), p. 76-79 (XGBoost), p. 80-82 (decision trees vs neural networks)"}
verified: false
---
# Tree ensembles: random forests and boosting

A single decision tree is easy to read, but it is not very accurate. Many trees together are. Tree ensembles are among the strongest
models for tables of data, and they need little tuning.

## One tree is unstable

Change one example in the cat data: make cat 6 floppy-eared with whiskers. The gains at the root change places (C2_W4.pdf p. 68):

| Split | Gain, original data | Gain, one cat changed |
|---|---|---|
| Ear shape | **0.28** | 0.12 |
| Whiskers | 0.12 | **0.28** |
| Face shape | 0.03 | 0.03 |

The root moves from ear shape to whiskers, so every split below it changes too. One example out of ten gave a completely different
tree. This is high variance in its purest form.

The fix is to train **many** trees on slightly different data and let them **vote**. One unlucky tree is outvoted by the others. For
a new animal with pointy ears, a face that is not round and whiskers, three trees on p. 69 say cat, not cat, cat. The ensemble says cat.
For regression, the ensemble takes the mean of the trees' predictions.

## Sampling with replacement

Where does the "slightly different data" come from? From the training set itself (p. 70-72). Put the $m$ examples in a bag. Draw one,
write it down, **put it back**, and repeat $m$ times. This is a **bootstrap sample**. It has the size of the training set, but some
examples appear twice or more, and others not at all.

What share of the examples does it contain? An example is missed by one draw with probability $1 - 1/m$, so by all $m$ draws with
probability $(1 - 1/m)^m$. This is about $e^{-1} \approx 0.37$ for large $m$. So each bootstrap sample holds about **63%** of the
different examples. For $m = 10$ it is 65%.

The 37% that a tree never saw are its **out-of-bag** examples. They are a free validation set for that tree. In scikit-learn,
`RandomForestClassifier(oob_score=True)` reports the accuracy on them.

## Bagging and random forests

**Bagged decision trees** (p. 74):

```
for b = 1 to B:
    draw a bootstrap sample of size m
    train a decision tree on it
predict by majority vote (or the mean for regression)
```

$B$ is often around 100. More trees rarely hurt accuracy. They only cost time, and the gain stops after a while.

Bagged trees still look alike: if one feature is very strong, nearly every tree puts it at the root. The **random forest** adds a second
source of variety (p. 75). At **each node**, the tree may choose only from a random subset of $k$ of the $n$ features. A common choice is
$k = \sqrt{n}$. Now some trees must start with other features. Their mistakes differ more, and a vote helps most when the voters make
different mistakes.

## Boosted trees and XGBoost

Bagging trains its trees independently. **Boosting** trains them one after another, and each new tree focuses on what the trees before
it got wrong. The slides give the intuition (p. 77): draw the next bootstrap sample so that misclassified examples are more likely to be
chosen. This is "deliberate practice" for the ensemble.

Modern gradient boosting does this a little differently. It does not resample. Each new tree is fitted directly to the remaining errors
(more exactly, to the gradient of the loss) of the ensemble so far, and its output is added with a small weight, the learning rate.

**XGBoost** is a fast open-source implementation of boosted trees (p. 78). It has good defaults for splitting and stopping, built-in
regularization, and a long record of winning competitions on tables of data. Its interface follows scikit-learn (p. 79):

```python
from xgboost import XGBClassifier     # or XGBRegressor

model = XGBClassifier()
model.fit(X_train, y_train)          # X_train, y_train, X_test: your own data
y_pred = model.predict(X_test)
```

XGBoost is a separate package. Scikit-learn's own `HistGradientBoostingClassifier` uses the same ideas and needs no extra install.

## A comparison

Five-fold cross-validation on scikit-learn's breast cancer data (569 examples, 30 numeric features), all with default settings:

| Model | Accuracy |
|---|---|
| one decision tree | 0.917 |
| bagged trees, $B = 100$ | 0.958 |
| random forest, 100 trees | 0.963 |
| `HistGradientBoostingClassifier` | 0.967 |

```python
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

X, y = load_breast_cancer(return_X_y=True)
print(cross_val_score(RandomForestClassifier(random_state=0), X, y, cv=5).mean())   # 0.963
```

The ensembles remove about half of the single tree's errors. The differences between the ensembles are small on this dataset. Trees
need no feature scaling, so there is no scaler in this code.

## Trees or neural networks?

The slides end with a comparison (p. 81-82):

| | Trees and tree ensembles | Neural networks |
|---|---|---|
| Tables (structured data) | work well | work well |
| Images, audio, text | not recommended | work well |
| Training speed | fast, so you can iterate quickly | can be slow |
| Interpretable | small single trees are | rarely |
| Transfer learning | no | yes: start from a pretrained model |
| Several models in one system | hard to train together | can be trained together end to end |

A sensible default for a table of data is a gradient-boosted ensemble. For images, sound and text, use a neural network, usually one that
was pretrained.

## Summary

- One tree changes completely after a small change of the data. Many trees that vote are stable.
- A bootstrap sample draws $m$ examples with replacement. It holds about 63% of the different examples.
- Bagging: one tree per bootstrap sample. Random forest: also a random subset of about $\sqrt{n}$ features at each node.
- Boosting adds trees one after another, each one aimed at the remaining errors. XGBoost is the classic implementation.
- Tables: try boosted trees first. Images, audio, text: neural networks.
