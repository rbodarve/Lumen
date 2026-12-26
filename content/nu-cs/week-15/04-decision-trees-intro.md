---
id: w15-04-decision-trees-intro
title: "Decision trees: structure, decision boundaries and top-down induction"
week: 15
order: 4
minutes: 35
objectives:
  - name the parts of a decision tree and trace a prediction from root to leaf
  - distinguish classification trees from regression trees
  - explain why tree boundaries are axis-parallel rectangles and what trees can represent
  - describe the top-down (ID3) induction loop and why it uses a greedy attribute choice
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/02_DecisionTrees.pdf (function approximation, sample dataset, decision tree, decision boundary, expressiveness, Ockham's razor, top-down induction, choosing the best attribute)"}
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/Decision Trees - Math.pdf (introduction, classification and regression trees)"}
verified: false
---
# Decision trees: structure, decision boundaries and top-down induction

The classifiers of the last few weeks draw one smooth boundary: a line, a hyperplane, or an RBF surface. A **decision tree** asks a chain of
simple questions instead, such as "is humidity high?". The course has two decks on trees: Eric Eaton's lecture slides (`02_DecisionTrees`)
and the department's "Decision Trees – Math" deck. This lesson covers the ideas; lessons 5 and 6 do the arithmetic.

## Learning as function approximation

Eaton's deck frames all supervised learning the same way. There is a set of instances X, a set of labels Y and an unknown target
function f: X → Y. We choose a hypothesis h from a set H that best matches f on the training pairs (xᵢ, yᵢ). For a decision tree,
H is the set of all trees over the features. Training picks one tree; prediction sorts a new x down that tree to a leaf.

## Anatomy of a tree

The deck's sample dataset records whether a tennis game was played, given outlook, temperature, humidity and wind.

```
                 Outlook?
         sunny /  overcast  \ rain
       Humidity?    Yes     Wind?
    high /  \ normal      strong / \ weak
       No    Yes             No    Yes
```

- Each **internal node** tests one feature.
- Each **branch** selects one value (or one side of a threshold).
- Each **leaf** gives the prediction: a class, or a probability for each class.

To classify ⟨outlook = sunny, temperature = hot, humidity = high, wind = weak⟩, start at the root: sunny → humidity → high → **No**.
Temperature is never asked. A tree can ignore features that do not help. Lesson 6 grows exactly this tree from the 14 training rows.

## Classification trees and regression trees

The math deck makes the split by output type. A tree whose leaves are categories ("go to the gym", "cherry") is a **classification
tree**. A tree whose leaves are numbers, such as a phone's price band, is a **regression tree**; each leaf then predicts the mean of the
training targets that reach it. The questions in the nodes work the same way in both.

## Decision boundaries are rectangles

With continuous features, a node tests a threshold, such as "diameter ≤ 3.5". Each test cuts the feature space with a line parallel to
an axis. A path of tests from root to leaf is a rectangle (a hyper-rectangle in more dimensions), and each leaf owns one rectangle.

This is a strength and a weakness. Trees capture interactions ("only big **and** red") with no feature engineering. But a diagonal
boundary, such as the reptile line x₂ = x₁ − 0.5 from lesson 2, needs a staircase of many small rectangles. One SVM line does it
in a single step.

## What trees can represent

- Any boolean function of the input features can be written as a tree: each row of its truth table becomes a path.
- The cost can be exponential: in the worst case the tree needs a leaf for every combination of features.
- Depth controls how much the tree can express. A depth-1 tree (a **decision stump**) uses one feature. XOR of two features needs
  depth 2: neither feature alone says anything about the label, so no stump can do better than chance.

Deep trees can fit almost any training set perfectly. That flexibility is why the next unit's random forests average many trees.

## Which tree? Ockham's razor

Many trees fit the training data. The deck's restaurant example shows a large tree built "from introspection" and asks whether it is
the best. The guiding principle is **Ockham's razor**: prefer the simplest explanation that fits. For trees, that means the smallest
tree consistent with the data.

Finding the provably smallest tree is NP-hard. So practical algorithms do not search for it. They grow a fairly small tree greedily.

## Top-down induction (ID3)

Quinlan's ID3 and C4.5 algorithms grow a tree from the root down:

```
grow(node, examples):
    if all examples have the same label: make node a leaf; stop
    A ← the "best" attribute for these examples
    for each value v of A:
        child ← new node for A = v
        grow(child, examples with A = v)
```

The only hard step is "best". The deck lists options: a random attribute, the one with the fewest values, the one with the most values,
or the one with the largest **expected information gain**. ID3 uses the last. A good attribute splits the examples into groups that are
nearly all one class. Lesson 5 measures that purity with the Gini impurity, as the math deck does. Lesson 6 measures it with entropy,
as ID3 does.

The choice is **greedy**: the algorithm picks the best split now and never revisits it. That is fast, but it can miss a better tree
whose first split looks poor on its own. XOR is the classic case: at the root, every split has zero gain. A greedy learner with
the rule "stop when no split helps" stops at once, although a depth-2 tree classifies XOR perfectly.

## Common mistakes

- Thinking a tree uses every feature. It uses only the ones its splits chose.
- Expecting smooth or diagonal boundaries. Every split is parallel to an axis.
- Believing a perfect training fit is a good sign. A tree deep enough to fit every row usually overfits.
