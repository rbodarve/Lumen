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

The "Decision Trees – Math" deck grows a complete tree on ten fruits, one split at a time. At each step it asks: which question
leaves the purest groups? It measures purity with the **Gini impurity**. This lesson repeats every calculation, so you can check the
deck's choices yourself. One of them turns out to be a tie.

## The fruit data

| red? | round? | diameter | label |
|:--|:--|--:|:--|
| yes | yes | 1 | cherry (four identical rows) |
| yes | no | 5 | apple |
| no | yes | 6 | orange |
| no | yes | 7 | orange |
| yes | no | 7 | apple |
| yes | no | 8 | apple |
| yes | no | 9 | apple |

There are three classes: 4 apples, 2 oranges and 4 cherries.

## Gini impurity of one node

For a node whose examples have class proportions p₁, …, p_K:

  Gini = 1 − Σₖ pₖ²

It is the chance that two examples drawn at random (with replacement) from the node have **different** labels. A pure node has
Gini 0. With two classes, the worst case is 0.5 (a 50/50 node).

The whole fruit set: 1 − (4/10)² − (2/10)² − (4/10)² = 1 − 0.36 = **0.64**.

## Gini of a split

A split makes two leaves. Weight each leaf's Gini by its share of the examples:

  Gini(split) = (n_left/n)·Gini(left) + (n_right/n)·Gini(right)

**"Is it red?"** The red leaf has 4 cherries and 4 apples: 1 − (4/8)² − (4/8)² = 0.5. The other leaf has 2 oranges: Gini 0.
Weighted: 8/10 × 0.5 + 2/10 × 0 = **0.4**.

**"Is it round?"** The round leaf has 4 cherries and 2 oranges: 1 − (4/6)² − (2/6)² = 0.444. The other leaf has 4 apples: Gini 0.
Weighted: 6/10 × 0.444 = **0.267** (exactly 4/15).

## Numeric features need a threshold

Diameter is a number, so the question is "diameter ≤ t?" for some t. The deck tries one threshold after another. The useful ones lie
between neighbouring sorted values: 3 (between 1 and 5), 5.5, 6.5, 7.5 and 8.5. The deck also tries 1 and 7.0, the values themselves:

| test | left leaf | right leaf | weighted Gini |
|:--|:--|:--|--:|
| diameter ≤ 1 | 4 cherries | 4 apples, 2 oranges | 0.267 |
| diameter ≤ 3 | 4 cherries | 4 apples, 2 oranges | 0.267 |
| diameter ≤ 5.5 | 4 cherries, 1 apple | 3 apples, 2 oranges | 0.400 |
| diameter ≤ 6.5 | 4 cherries, 1 apple, 1 orange | 3 apples, 1 orange | 0.450 |
| diameter ≤ 7.0 | 4 cherries, 2 apples, 2 oranges | 2 apples | 0.500 |
| diameter ≤ 7.5 | 4 cherries, 2 apples, 2 oranges | 2 apples | 0.500 |
| diameter ≤ 8.5 | 4 cherries, 3 apples, 2 oranges | 1 apple | 0.578 |

Two pairs of rows are identical splits: "≤ 1" and "≤ 3" send the same fruits left, and so do "≤ 7.0" and "≤ 7.5". Any threshold
between two neighbouring values gives the same split, so only the midpoints need testing. The best diameter test is **≤ 1 (or ≤ 3)**,
with 0.267. The deck selects it as diameter's representative.

## Choosing the root

| candidate | weighted Gini |
|:--|--:|
| red? | 0.400 |
| **round?** | **0.267** |
| **diameter ≤ 1** | **0.267** |

"Round?" and "diameter ≤ 1" **tie**: both are exactly 4/15. The deck prints 0.26664 for one and 0.2666 for the other, and says that
"round?" is the lowest. That difference comes only from rounding (0.26664 is even the larger number). Either question is a valid root.
This lesson follows the deck and puts "round?" at the top. Its "not round" side holds 4 apples: pure, so it
becomes a leaf that says **apple**.

## The second split

The round side holds 4 cherries and 2 oranges. Score the remaining questions on these six fruits only:

- "Is it red?": 4 cherries | 2 oranges → Gini 0.
- "Diameter ≤ 1?": 4 cherries | 2 oranges → Gini 0.

Both are perfect. The deck says that either one works and picks "red?". Both leaves are pure, so the tree is finished:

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

X = np.array([[1, 1, 1]] * 4 + [[1, 0, 5], [0, 1, 6], [0, 1, 7], [1, 0, 7], [1, 0, 8], [1, 0, 9]])
y = ["cherry"] * 4 + ["apple", "orange", "orange", "apple", "apple", "apple"]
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

With `random_state=0` the root is the same. At the second level scikit-learn meets the same tie and picks diameter instead of red.
scikit-learn breaks ties at random, so another seed can give another tree. Over 100 seeds, 51 trees put diameter at the root and 49 put
"round" there. All of them have zero training error. In the tree above, the second threshold is 3.5, the
midpoint between 1 and 6, because only the round fruits are left at that node. It encodes yes/no as 1/0, so "round ≤ 0.5" means
"not round". Both trees classify all ten fruits correctly. They differ on new fruit: a small orange of diameter 2 is "cherry" to
this scikit-learn tree and "orange" to the deck's tree.

## Common mistakes

- Averaging the two leaves' Gini without weights. A leaf with one example must count less than a leaf with six.
- Testing every value as a threshold. Midpoints between sorted neighbours are enough.
- Recomputing the second split on the whole data set. Each node scores splits on its own examples only.
