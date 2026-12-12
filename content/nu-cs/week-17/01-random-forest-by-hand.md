---
id: w17-01-random-forest-by-hand
title: "A random forest by hand: bootstrap, random features, vote"
week: 17
order: 1
minutes: 35
objectives:
  - build a bootstrapped dataset the same size as the original and name its out-of-bag rows
  - grow a tree that considers only a random subset of features at each node
  - classify a new example by majority vote and read the vote counts as a confidence
  - explain why variety between trees is what makes the forest better than one tree
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/Random Forest (new).pdf (what is random forest, fruits example, creating a random forest, using a random forest)"}
verified: false
---
# A random forest by hand: bootstrap, random features, vote

Week 16 explained why averaging trees helps. The department's "Introduction to Random Forest" deck shows how a forest is actually
built, using the same seven fruits as the decision-tree math deck in week 15. This lesson follows its steps with real numbers.

| row | red? | round? | diameter | label |
|--:|:--|:--|--:|:--|
| 0 | yes | yes | 1 | cherry |
| 1 | yes | no | 5 | apple |
| 2 | no | yes | 6 | orange |
| 3 | no | yes | 7 | orange |
| 4 | yes | no | 7 | apple |
| 5 | yes | no | 8 | apple |
| 6 | yes | no | 9 | apple |

## Step 1: a bootstrapped dataset

Draw 7 rows from the 7, **with replacement**. The deck stresses the key detail: the same row may be picked more than once. Its own
example picks an orange, an apple, a cherry, and then the same cherry again.

Three bootstraps drawn with NumPy (`np.random.default_rng(0).integers(0, 7, 7)`, three times):

| tree | rows drawn | labels | left out (out-of-bag) |
|--:|:--|:--|:--|
| 1 | 5, 4, 3, 1, 2, 0, 0 | apple, apple, orange, apple, orange, cherry, cherry | 6 |
| 2 | 0, 1, 5, 4, 6, 3, 4 | cherry, apple, apple, apple, apple, orange, apple | 2 |
| 3 | 6, 5, 4, 3, 3, 6, 1 | apple, apple, apple, orange, orange, apple, apple | 0, 2 |

Each tree sees a slightly different version of the data. Tree 3 never sees the cherry, so it can never predict "cherry". The rows a
tree did not see are its **out-of-bag** rows; week 16 used them for a free validation score.

## Step 2: a random subset of features at each node

Grow a decision tree on the bootstrapped data, with one change: at **each node**, choose the best split from a random subset of the
features, not from all of them. The deck's example lets the first node consider only "round?" and "red?", so diameter cannot be used
there even if it would be better.

With three features, a subset of two is typical. scikit-learn calls this `max_features`; its default for classification is
√(number of features), rounded down. Gini impurity (week 15) still picks the best split among the allowed features.

## Step 3: repeat

Go back to step 1: a new bootstrap, a new tree, new random feature subsets at every node. The deck draws three trees because that is
what fits on a slide; real forests use 100 or more. Because each tree sees different rows and different features, the forest holds a
**wide variety of trees**, and that variety is the point.

## Step 4: vote

To classify a new fruit, run it down every tree and count the votes. The deck's unknown fruit is red, not round, diameter 5. Its
trees vote, and the majority says apple, so the forest says **apple**.

The same with scikit-learn, 100 trees and two features per split:

```python
import numpy as np
from collections import Counter
from sklearn.ensemble import RandomForestClassifier

X = np.array([[1, 1, 1], [1, 0, 5], [0, 1, 6], [0, 1, 7], [1, 0, 7], [1, 0, 8], [1, 0, 9]])
y = np.array(["cherry", "apple", "orange", "orange", "apple", "apple", "apple"])
rf = RandomForestClassifier(n_estimators=100, max_features=2, oob_score=True, random_state=0).fit(X, y)
```

| new fruit | votes | forest says |
|:--|:--|:--|
| red, not round, diameter 5 | apple 92, orange 6, cherry 2 | apple |
| not red, round, diameter 2 | orange 67, cherry 32, apple 1 | orange |

The vote counts carry information that one tree cannot give. The first fruit is a clear apple. The second, a small round fruit that
is not red, splits the forest: a third of the trees call it a cherry, because diameter is close to the cherry's. scikit-learn's
`predict_proba` reports these shares (strictly, it averages each tree's leaf probabilities, which here equal the vote shares because
the leaves are pure).

The out-of-bag accuracy is 0.857: 6 of the 7 fruits are classified correctly by the trees that never saw them. With seven rows, that
number is only an illustration.

## Why the variety matters

One tree is a single opinion with high variance (week 16). Trees grown on the same data with all features available would mostly
agree, including on their mistakes, and averaging them would change little. Bootstrapping and per-node feature sampling make the trees
**disagree in different places**. Errors that are not shared tend to cancel in the vote; patterns that every tree finds survive it.

## Common mistakes

- Sampling without replacement. Then every bootstrap is the whole dataset reshuffled, and every tree is the same.
- Choosing the feature subset once per tree. A random forest draws a new subset at every node.
- Reading a 51–49 vote as confidently as a 99–1 vote.
