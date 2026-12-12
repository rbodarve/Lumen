---
id: w15-05-gini-impurity
title: "Building a tree by hand with Gini impurity"
week: 15
order: 5
minutes: 40
objectives:
  - compute the Gini impurity of a node and the weighted Gini of a split
  - score yes/no features and numeric thresholds on the course's fruit data
  - choose the root and the next split exactly as the math deck does
  - compare the hand-built tree with scikit-learn's DecisionTreeClassifier
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/Decision Trees - Math.pdf (fruits example, Gini impurity, numeric thresholds, building a decision tree)"}
verified: false
---
# Building a tree by hand with Gini impurity

The "Decision Trees – Math" deck grows a complete tree on seven fruits, one split at a time. At each step it asks: which question
leaves the purest groups? It measures purity with the **Gini impurity**. This lesson repeats every calculation, so you can check the
deck's choices yourself.

## The fruit data

| red? | round? | diameter | label |
|:--|:--|--:|:--|
| yes | yes | 1 | cherry |
| yes | no | 5 | apple |
| no | yes | 6 | orange |
| no | yes | 7 | orange |
| yes | no | 7 | apple |
| yes | no | 8 | apple |
| yes | no | 9 | apple |

There are three classes: 4 apples, 2 oranges and 1 cherry.

## Gini impurity of one node

For a node whose examples have class proportions p₁, …, p_K:

  Gini = 1 − Σₖ pₖ²

It is the chance that two examples drawn at random (with replacement) from the node have **different** labels. A pure node has
Gini 0. With two classes, the worst case is 0.5 (a 50/50 node).

The whole fruit set: 1 − (4/7)² − (2/7)² − (1/7)² = 1 − 21/49 = **0.571**.

## Gini of a split

A split makes two leaves. Weight each leaf's Gini by its share of the examples:

  Gini(split) = (n_left/n)·Gini(left) + (n_right/n)·Gini(right)

**"Is it red?"** The red leaf has 1 cherry and 4 apples: 1 − (1/5)² − (4/5)² = 0.32. The other leaf has 2 oranges: Gini 0.
Weighted: 5/7 × 0.32 + 2/7 × 0 = **0.229**.

**"Is it round?"** The round leaf has 1 cherry and 2 oranges: 1 − (1/3)² − (2/3)² = 0.444. The other leaf has 4 apples: Gini 0.
Weighted: 3/7 × 0.444 = **0.190**.

## Numeric features need a threshold

Diameter is a number, so the question is "diameter ≤ t?" for some t. The deck tries one threshold after another. The useful ones lie
between neighbouring sorted values: 3 (between 1 and 5), 5.5, 6.5, 7.5 and 8.5. The deck also tries 1 and 7.0, the values themselves:

| test | left leaf | right leaf | weighted Gini |
|:--|:--|:--|--:|
| diameter ≤ 1 | cherry | 4 apples, 2 oranges | 0.381 |
| diameter ≤ 3 | cherry | 4 apples, 2 oranges | 0.381 |
| diameter ≤ 5.5 | cherry, apple | 3 apples, 2 oranges | 0.486 |
| diameter ≤ 6.5 | cherry, apple, orange | 3 apples, 1 orange | 0.500 |
| diameter ≤ 7.0 | 2 apples, 2 oranges, cherry | 2 apples | 0.457 |
| diameter ≤ 7.5 | 2 apples, 2 oranges, cherry | 2 apples | 0.457 |
| diameter ≤ 8.5 | 3 apples, 2 oranges, cherry | 1 apple | 0.524 |

Two pairs of rows are identical splits: "≤ 1" and "≤ 3" send the same fruits left, and so do "≤ 7.0" and "≤ 7.5". Any threshold
between two neighbouring values gives the same split, so only the midpoints need testing. The best diameter test is **≤ 1 (or ≤ 3)**,
with 0.381. The deck selects it as diameter's representative.

## Choosing the root

| candidate | weighted Gini |
|:--|--:|
| red? | 0.229 |
| **round?** | **0.190** |
| diameter ≤ 1 | 0.381 |

"Round?" leaves the purest groups, so it goes at the top, as the deck concludes. Its "not round" side holds 4 apples: pure, so it
becomes a leaf that says **apple**.

## The second split

The round side holds 1 cherry and 2 oranges. Score the remaining questions on these three fruits only:

- "Is it red?": cherry | 2 oranges → Gini 0.
- "Diameter ≤ 1?": cherry | 2 oranges → Gini 0.

Both are perfect. The deck picks "red?". Both leaves are pure, so the tree is finished:

```
            round?
       yes /      \ no
        red?       apple
   yes /    \ no
  cherry   orange
```

## scikit-learn's version

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text

X = np.array([[1, 1, 1], [1, 0, 5], [0, 1, 6], [0, 1, 7], [1, 0, 7], [1, 0, 8], [1, 0, 9]])
y = ["cherry", "apple", "orange", "orange", "apple", "apple", "apple"]
t = DecisionTreeClassifier(random_state=0).fit(X, y)       # criterion="gini" is the default
print(export_text(t, feature_names=["red", "round", "diameter"]))
```

```
|--- round <= 0.50
|   |--- class: apple
|--- round >  0.50
|   |--- diameter <= 3.50
|   |   |--- class: cherry
|   |--- diameter >  3.50
|   |   |--- class: orange
```

The root is the same. At the second level scikit-learn meets the same tie and picks diameter instead of red. Its threshold is 3.5, the
midpoint between 1 and 6, because only the round fruits are left at that node. It encodes yes/no as 1/0, so "round ≤ 0.5" means
"not round". Both trees classify all seven fruits correctly. They differ on new fruit: a small orange of diameter 2 is "cherry" to
scikit-learn and "orange" to the deck's tree.

## Common mistakes

- Averaging the two leaves' Gini without weights. A leaf with one example must count less than a leaf with six.
- Testing every value as a threshold. Midpoints between sorted neighbours are enough.
- Recomputing the second split on the whole data set. Each node scores splits on its own examples only.
