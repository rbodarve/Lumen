---
id: w15-06-entropy-information-gain
title: "Entropy, information gain and ID3 on the tennis data"
week: 15
order: 6
minutes: 45
objectives:
  - compute entropy in bits and connect it to optimal code length (Huffman)
  - compute information gain as parent entropy minus weighted child entropy
  - check the deck's 30-instance worked example
  - grow the full ID3 tree on the 14-day tennis data and compare entropy with Gini
sources:
  - {id: nu-ccmaclrl, scope: "8 - Decision Trees/02_DecisionTrees.pdf (information gain, impurity/entropy, Huffman code, 2-class cases, sample entropy, calculating information gain, entropy-based automatic decision tree construction)"}
verified: false
---
# Entropy, information gain and ID3 on the tennis data

Lesson 5 scored splits with the Gini impurity. Eaton's deck uses the measure from Quinlan's ID3: **entropy**, and the drop in entropy
a split achieves, the **information gain**. This lesson computes both, checks the deck's worked example and grows the tennis tree from
lesson 4.

## Entropy

For a random variable X with n possible values:

  H(X) = − Σᵢ P(X = i) · log₂ P(X = i)

The deck reads it through information theory. The most efficient code spends −log₂ P(X = i) bits on value i, so H(X) is the expected
number of bits per message. Rare values get long codes; common values get short ones.

The deck's **Huffman code** example makes this concrete. Four symbols have probabilities A 0.125, B 0.125, C 0.25 and D 0.5.
Huffman's method repeatedly merges the two least likely symbols, which gives the codes A = 000, B = 001, C = 01, D = 1. The average
length is 0.125·3 + 0.125·3 + 0.25·2 + 0.5·1 = **1.75 bits**. The entropy of that distribution is also exactly 1.75 bits. Huffman
codes reach the entropy exactly when every probability is a power of ½, as here.

## Two-class extremes

- All examples in one class: H = −1·log₂ 1 = **0**. Minimum impurity.
- Half in each class: H = −0.5·log₂ 0.5 − 0.5·log₂ 0.5 = **1 bit**. Maximum impurity.

Entropy and Gini rise and fall together, on different scales:

| p (class 1 share) | Gini | entropy |
|--:|--:|--:|
| 0.5 | 0.500 | 1.000 |
| 0.25 | 0.375 | 0.811 |
| 0.1 | 0.180 | 0.469 |

In practice they usually choose the same split. Entropy needs a logarithm, so Gini is slightly cheaper to compute.
scikit-learn uses Gini by default.

## Information gain

  Gain = entropy(parent) − Σ_children (n_child / n) · entropy(child)

It is the expected reduction in entropy of the label after sorting the examples by an attribute. In information-theory terms it is the
**mutual information** between the attribute and the label.

The deck's worked example has 30 instances: 14 of one class and 16 of the other.

- Parent: −(14/30)log₂(14/30) − (16/30)log₂(16/30) = **0.997**. The slide prints 0.996; the exact value rounds to 0.997.
- Child 1: 17 instances, 13 and 4 → entropy 0.787.
- Child 2: 13 instances, 1 and 12 → entropy 0.391.
- Weighted child entropy: 17/30 × 0.787 + 13/30 × 0.391 = 0.446 + 0.169 = **0.616** (the slide shows 0.615).
- Gain ≈ 0.997 − 0.616 = **0.381** bits.

## ID3 on the tennis data

The deck's sample dataset is the classic 14-day "play tennis" table from Tom Mitchell's textbook: 9 days Yes, 5 days No.

  H(S) = −(9/14)log₂(9/14) − (5/14)log₂(5/14) = **0.940**.

Information gain of each attribute at the root:

| attribute | gain |
|:--|--:|
| **Outlook** | **0.247** |
| Humidity | 0.152 |
| Wind | 0.048 |
| Temperature | 0.029 |

Outlook wins. Its overcast branch has 4 days, all Yes, so it is a leaf. The other branches recurse on their own days:

- **Sunny** (5 days, 2 Yes, H = 0.971): Humidity gains 0.971, Temperature 0.571, Wind 0.020. Humidity splits it perfectly.
- **Rain** (5 days, 3 Yes, H = 0.971): Wind gains 0.971, Temperature and Humidity 0.020. Wind splits it perfectly.

The result is the tree drawn in lesson 4. Temperature never appears: on these days it adds nothing once outlook, humidity and wind are
known. The deck's query ⟨sunny, hot, high, weak⟩ follows sunny → humidity high → **No**.

```python
from collections import Counter
from math import log2


def entropy(labels):
    n = len(labels)
    return -sum(c / n * log2(c / n) for c in Counter(labels).values())


def gain(rows, i):                  # rows are tuples; the label is the last item
    n = len(rows)
    rest = 0.0
    for v in set(r[i] for r in rows):
        sub = [r[-1] for r in rows if r[i] == v]
        rest += len(sub) / n * entropy(sub)
    return entropy([r[-1] for r in rows]) - rest
```

## A bias to know about

Information gain favours attributes with many values. A "day number" column with 14 unique values would split the table into 14
pure leaves and get the maximum gain, 0.940, while predicting nothing about a new day. Quinlan's C4.5 counters this with the **gain
ratio**, which divides the gain by the entropy of the attribute's own value distribution. It reduces the bias but does not remove it. Here
the day number gets 0.940 / log₂ 14 = 0.247, and outlook gets 0.247 / 1.577 = 0.156. The day number still wins, so drop ID columns
yourself. The deck notes that
Quinlan proposed the gain ratio after ID3.

scikit-learn's trees (`criterion="entropy"` or `"gini"`) are binary. A three-valued attribute such as outlook becomes yes/no tests on
encoded columns, so its trees can look different from ID3's while following the same idea.

## Common mistakes

- Using the natural log. Then entropy is in nats, and a 50/50 node scores 0.693 instead of 1.
- Adding the children's raw entropies instead of weighting them by size.
- Trusting a high gain from an ID-like column. Check how many values the attribute has.
