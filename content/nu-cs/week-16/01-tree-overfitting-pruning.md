---
id: w16-01-tree-overfitting-pruning
title: "When to stop growing a tree: base cases, overfitting and pruning"
week: 16
order: 1
minutes: 40
objectives:
  - state the two safe base cases for stopping recursion and why a "small gain" rule fails on XOR
  - explain why an unrestricted tree reaches zero training error and what that costs
  - control tree size with max_depth, min_samples_leaf and cost-complexity pruning (ccp_alpha)
  - read a depth sweep and pick a tree size by validation, not by training accuracy
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/lecture11.pdf (learning decision trees, base cases, the problem with proposed case 3, decision trees will overfit)"}
verified: false
---
# When to stop growing a tree: base cases, overfitting and pruning

Week 15 grew trees until every leaf was pure. David Sontag's lecture slides (`lecture11.pdf`, adapted from Guestrin, Moore and
Zettlemoyer) ask the next question: **when should the recursion stop?** The answer leads straight to the biggest weakness of decision
trees, and to the fixes that random forests later build on.

## Two safe base cases

The lecture lists two situations in which a node must become a leaf:

1. **All records at the node have the same label.** There is nothing left to separate.
2. **All records have identical inputs on the remaining attributes.** No test can tell them apart, even if their labels differ.
   The leaf then predicts the majority label.

Both rules are safe: splitting further is either pointless or impossible.

## The tempting third rule

The lecture then proposes a third base case: "stop if every attribute has a small information gain". It sounds like a cheap way to
keep trees small. It is not a good idea, and XOR shows why.

| a | b | y = a XOR b |
|:-:|:-:|:-:|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

At the root, splitting on a leaves two children that are each half 0 and half 1, exactly like the parent. The gain is 0. The same
holds for b. Rule 3 stops at once and predicts a constant: 50% accuracy. Without rule 3 the tree splits on a anyway, then on b in each
child, and reaches 100% at depth 2 (scikit-learn's tree does exactly this). In scikit-learn, rule 3 is the `min_impurity_decrease`
parameter. Set it to even 0.000001 and the XOR tree stays a single leaf. An attribute can be useless alone and decisive in
combination. The lecture's conclusion: grow the tree, then **prune** it afterwards.

## Trees overfit

The lecture puts it bluntly: standard decision trees have no learning bias. With no label noise, a fully grown tree always reaches
**zero training error**: it can keep splitting until each leaf holds one example. (Precisely:
zero error needs only that no two identical inputs carry different labels.) That flexibility means high variance. A slightly
different training set gives a very different tree.

Here is a depth sweep on noisy "two moons" data (`make_moons(400, noise=0.3, random_state=0)`: 400 points, half for training, half for
testing):

| max_depth | leaves | train accuracy | test accuracy |
|--:|--:|--:|--:|
| 1 | 2 | 0.830 | 0.795 |
| 2 | 4 | 0.880 | 0.880 |
| 3 | 8 | 0.885 | **0.905** |
| 4 | 13 | 0.900 | 0.890 |
| 6 | 19 | 0.945 | 0.885 |
| 8 | 26 | 0.980 | 0.880 |
| none (grows to depth 12) | 31 | **1.000** | 0.885 |

These points are noisy, but no two share a position, so training accuracy climbs all the way to 1.0. Test accuracy peaks at depth 3 and then drifts down. The extra 23 leaves of the full tree
mostly memorise noise. The lecture's own plot has the same shape: test accuracy peaks near 0.75 for a tree of 10 to 20 nodes, then
falls below 0.70 while training accuracy keeps rising. The test differences here are small, a few points on 200 test examples, so in practice you would choose the
depth by cross-validation rather than one split.

## Three ways to keep trees simple

The lecture lists strategies for preferring simpler trees. scikit-learn exposes each as a parameter:

**Fixed depth** (`max_depth`). The simplest limit, used in the table above.

**Minimum samples per leaf** (`min_samples_leaf`). A split is allowed only if each child keeps at least that many examples.

| min_samples_leaf | leaves | train | test |
|--:|--:|--:|--:|
| 1 | 31 | 1.000 | 0.885 |
| 5 | 19 | 0.925 | 0.885 |
| 10 | 11 | 0.910 | 0.860 |
| 20 | 9 | 0.845 | 0.810 |

Too large a minimum underfits, just as too small a depth does.

**Pruning after growing** (`ccp_alpha`). Grow the full tree, then cut back branches whose extra accuracy does not pay for their size.
Cost-complexity pruning minimises

  training cost + α · (number of leaves).

The textbook cost is the training error. scikit-learn uses the total impurity of the leaves (Gini by default), weighted by their share
of the samples.

Each value of α gives one subtree; `cost_complexity_pruning_path` lists the 15 values at which this tree changes.

| ccp_alpha | leaves | train | test |
|--:|--:|--:|--:|
| 0 | 31 | 1.000 | 0.885 |
| 0.005 | 19 | 0.970 | 0.895 |
| 0.01 | 8 | 0.930 | 0.875 |
| 0.02 | 3 | 0.880 | 0.880 |

Pruning matches the lecture's advice for XOR: the tree is allowed to find splits that only pay off one level down, and the useless
ones are removed afterwards.

```python
from sklearn.model_selection import GridSearchCV
from sklearn.tree import DecisionTreeClassifier

search = GridSearchCV(DecisionTreeClassifier(random_state=0),
                      {"max_depth": [2, 3, 4, 6, 8, None], "min_samples_leaf": [1, 5, 10]}, cv=5)
```

On the 200 training points this search picks `max_depth=2` (cross-validated accuracy 0.855, test accuracy 0.880). Depth 3 has the same
cross-validated score. So the "best" depth 3 of the first table was partly luck of the test set.

The fourth strategy on the lecture's list is different in kind: instead of making one tree simpler, average many trees. That is the
**random forest**, lesson 5.

## Common mistakes

- Reporting a full tree's training accuracy. It is 100% by construction and says nothing.
- Stopping when gains are small. XOR-like interactions are lost; prune afterwards instead.
- Tuning depth on the test set. Use cross-validation on the training data.
