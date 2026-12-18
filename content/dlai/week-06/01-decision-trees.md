---
id: w06-01-decision-trees
title: "Decision trees: the model and how it grows"
week: 6
order: 1
minutes: 40
objectives:
  - predict with a decision tree by walking from the root to a leaf
  - name the two decisions of tree learning
  - list the rules for when to stop splitting
  - explain why a smaller tree can be the better tree
sources:
  - {id: dlai-slides-mls, scope: "C2_W4.pdf p. 2-23 (decision tree model, learning process), p. 32-53 (recursive splitting)"}
verified: false
---
# Decision trees: the model and how it grows

Weeks 4 and 5 fitted models with gradient descent: weights, a cost and many small steps. A decision tree learns in a completely
different way. It asks one yes/no question, splits the data into two groups, and asks the next question in each group. There is no
gradient and no learning rate.

## The running example

The slides use ten animals. Three features describe each animal, and the label says whether it is a cat:

| # | Ear shape | Face shape | Whiskers | Cat |
|---|---|---|---|---|
| 1 | pointy | round | present | 1 |
| 2 | floppy | not round | present | 1 |
| 3 | floppy | round | absent | 0 |
| 4 | pointy | not round | present | 0 |
| 5 | pointy | round | present | 1 |
| 6 | pointy | round | absent | 1 |
| 7 | floppy | not round | absent | 0 |
| 8 | pointy | round | absent | 1 |
| 9 | floppy | round | absent | 0 |
| 10 | floppy | round | absent | 0 |

Each feature has two values. Lesson 3 handles features with more values and features that are numbers.

## The model

A tree has three kinds of nodes:

- The **root node** at the top holds the first question.
- **Decision nodes** hold the later questions.
- **Leaf nodes** at the bottom hold the prediction.

This is the tree that the slides grow (C2_W4.pdf p. 4):

```
                 Ear shape?
            pointy /      \ floppy
          Face shape?      Whiskers?
       round /   \ not   present /  \ absent
          Cat   Not cat       Cat    Not cat
```

To predict, start at the root and follow the answers. A new animal with pointy ears, a round face and whiskers goes left, then left
again: Cat. The whiskers are never asked, because this path does not need them.

Many trees fit the same data. The slides show several of them (p. 5). Some are deep, some are shallow, and they predict differently for
new animals. The learning algorithm must choose one.

## Two decisions

Tree learning makes two decisions again and again.

**Decision 1: which feature to split on.** Choose the split that makes the two groups as **pure** as possible. A pure group holds only
cats or only non-cats. Ear shape gives the groups 4 of 5 cats and 1 of 5 cats. Face shape gives 4 of 7 and 1 of 3. Ear shape sorts the
animals better. Lesson 2 turns "purer" into a number, the information gain.

**Decision 2: when to stop splitting.** The slides give four rules (p. 20-22):

1. The node is 100% one class. Nothing is left to sort.
2. A split would make the tree deeper than a **maximum depth**.
3. The improvement in purity would be smaller than a threshold.
4. The node holds fewer examples than a threshold.

When a node stops, it becomes a leaf. It predicts the majority class of its examples.

Rules 2 to 4 are not needed to fit the training set. They exist to keep the tree small. A tree that keeps splitting until every leaf is
pure can memorize the training set, noise included. This is overfitting, the high variance of week 4. A maximum depth or a minimum leaf
size is the tree's version of regularization.

## Recursive splitting

After the first split, each branch is a smaller version of the same problem: some examples and some features. So the algorithm calls
itself on each branch (p. 32-53):

```
build(examples, depth):
    if a stop rule holds:
        return a leaf with the majority class
    choose the best feature
    left  = build(examples with feature = yes, depth + 1)
    right = build(examples with feature = no,  depth + 1)
    return a decision node (feature, left, right)
```

On the cat data, the pointy branch has animals 1, 4, 5, 6 and 8. Face shape sorts them perfectly. The floppy branch has animals 2, 3, 7,
9 and 10. Whiskers sort them perfectly. All four leaves are pure, so rule 1 stops the growth at depth 2.

## In scikit-learn

```python
from sklearn.tree import DecisionTreeClassifier, export_text

X = [[1, 1, 1], [0, 0, 1], [0, 1, 0], [1, 0, 1], [1, 1, 1],    # pointy, round, whiskers (1 = yes)
     [1, 1, 0], [0, 0, 0], [1, 1, 0], [0, 1, 0], [0, 1, 0]]
y = [1, 1, 0, 0, 1, 1, 0, 1, 0, 0]
tree = DecisionTreeClassifier(criterion="entropy", max_depth=3).fit(X, y)
print(export_text(tree, feature_names=["pointy", "round", "whiskers"]))
```

The printed tree is the one above. `max_depth` and `min_samples_leaf` are the stop rules 2 and 4. `min_impurity_decrease` is rule 3.

## Summary

- A tree predicts by following yes/no questions from the root to a leaf. The leaf gives the majority class.
- Learning makes two decisions: which feature to split on (the purest split), and when to stop.
- Stop when a node is pure, too deep, gains too little, or holds too few examples.
- Growing is recursive: each branch is the same problem on fewer examples.
- The stop rules keep the tree small, which limits overfitting.
