---
id: w06-02-entropy-information-gain
title: "Entropy and information gain"
week: 6
order: 2
minutes: 45
objectives:
  - compute the entropy of a node from its share of positive examples
  - compute the information gain of a split
  - choose the best split of the cat example by hand
  - explain why entropy works better than the error rate for choosing splits
sources:
  - {id: dlai-slides-mls, scope: "C2_W4.pdf p. 24-31 (measuring purity, entropy, choosing a split, information gain, putting it together)"}
verified: false
---
# Entropy and information gain

Lesson 1 said: choose the split that makes the groups purest. This lesson turns "pure" into a number. Then the best split is simply the
one with the largest number.

## Entropy

Let $p_1$ be the share of positive examples (cats) in a node. The **entropy** of the node is

$$H(p_1) = -p_1 \log_2 p_1 - (1 - p_1) \log_2 (1 - p_1)$$

with the convention $0 \log_2 0 = 0$ (C2_W4.pdf p. 26).

| $p_1$ | 0 | 0.1 | 0.25 | 1/3 | 0.5 | 0.8 | 1 |
|---|---|---|---|---|---|---|---|
| $H(p_1)$ | 0 | 0.47 | 0.81 | 0.92 | **1** | 0.72 | 0 |

A pure node has entropy 0. A 50/50 node has entropy 1, the maximum. The curve is symmetric: 80% cats is as impure as 20% cats.

Entropy is the log loss of week 4 in another form. If a node predicts the probability $p_1$ for each of its examples, the mean log loss
over those examples is exactly $H(p_1)$, only with the natural logarithm instead of $\log_2$. The base 2 only scales the numbers, so that
the maximum is 1.

## Information gain

A split sends $w^{\text{left}}$ of the examples to the left and $w^{\text{right}}$ to the right, as shares of the node. The
**information gain** is the drop in entropy:

$$\text{gain} = H(p_1^{\text{root}}) - \left( w^{\text{left}} H(p_1^{\text{left}}) + w^{\text{right}} H(p_1^{\text{right}}) \right)$$

The weights matter. A split that makes 1 example perfectly pure and leaves 99 mixed has done almost nothing. Without weights, its pure
side would count as much as the 99.

## The cat example by hand

The root has 5 cats of 10, so $H(0.5) = 1$. The three possible splits (C2_W4.pdf p. 28):

| Split | Left | Right | Weighted entropy | Gain |
|---|---|---|---|---|
| Ear shape | 4 of 5 cats, $H = 0.72$ | 1 of 5, $H = 0.72$ | $0.5 \cdot 0.72 + 0.5 \cdot 0.72 = 0.72$ | **0.28** |
| Face shape | 4 of 7, $H = 0.99$ | 1 of 3, $H = 0.92$ | $0.7 \cdot 0.99 + 0.3 \cdot 0.92 = 0.97$ | 0.03 |
| Whiskers | 3 of 4, $H = 0.81$ | 2 of 6, $H = 0.92$ | $0.4 \cdot 0.81 + 0.6 \cdot 0.92 = 0.88$ | 0.12 |

Ear shape wins. Now repeat inside each branch, with the examples of that branch only:

| Branch | Face shape | Whiskers |
|---|---|---|
| Pointy (4 of 5 cats) | **0.72** | 0.17 |
| Floppy (1 of 5 cats) | 0.32 | **0.72** |

Each winner makes both of its children pure, so the gain equals the whole entropy of the branch, 0.72. The tree is complete. It is the
tree of lesson 1.

## The whole algorithm

1. Start with all examples at the root.
2. Compute the information gain of every possible split, and choose the largest.
3. Split the examples, and create the left and the right branch.
4. Repeat steps 2-3 on each branch until a stop rule holds (lesson 1). One of the rules is "the gain is below a threshold".

This is a **greedy** algorithm. It chooses the best split now and never looks back. It does not search for the best tree as a whole,
because there are far too many trees. The result is usually good, but not always the smallest or the most accurate tree.

## Why not the error rate?

The error rate of a node, $\min(p_1, 1 - p_1)$, also measures impurity. Why not use it?

Take a node with 8 cats of 10. Its error rate is 0.2: it predicts "cat" and is wrong twice. One split sends 4 cats to the left, and 4
cats and 2 other animals to the right.

| Measure | Before | After, weighted | Gain |
|---|---|---|---|
| Error rate | 0.2 | $0.4 \cdot 0 + 0.6 \cdot \tfrac{1}{3} = 0.2$ | **0** |
| Entropy | 0.72 | $0.4 \cdot 0 + 0.6 \cdot 0.92 = 0.55$ | **0.17** |

The split created a pure node. This is real progress, and a later split of the right branch can build on it. But both children still
predict "cat", so the number of mistakes does not change, and the error rate sees no gain. Entropy is curved. It rewards every step
towards purity, even when the majority class stays the same.

## Gini impurity

Scikit-learn's default is not entropy but **Gini impurity**: $1 - p_1^2 - (1 - p_1)^2$. It is also 0 for a pure node and largest at
50/50 (0.5). It is a little faster to compute, because it has no logarithm. In practice, entropy and Gini almost always choose the same
splits. Use `criterion="entropy"` to follow the slides.

## Summary

- Entropy $H(p_1)$ is 0 for a pure node and 1 for a 50/50 node.
- Information gain = entropy of the node − the weighted entropy of its children.
- Choose the split with the largest gain. Repeat in each branch. The algorithm is greedy.
- Cat example: ear shape 0.28, whiskers 0.12, face shape 0.03.
- Entropy rewards progress that the error rate cannot see. Gini impurity behaves almost the same.
