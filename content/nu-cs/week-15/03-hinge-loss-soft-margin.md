---
id: w15-03-hinge-loss-soft-margin
title: "Soft-margin SVM: the hinge loss and training by subgradient descent"
week: 15
order: 3
minutes: 45
objectives:
  - compute the hinge loss max(0, 1 − y·f(x)) for correct, in-margin and misclassified points
  - write the soft-margin objective ½‖w‖² + C Σ hinge and explain the role of C
  - show how one outlier shrinks a hard margin and how a small C ignores it
  - train a linear SVM from scratch with subgradient descent and compare it with scikit-learn
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/Support Vector Machine - Math.pdf (soft margin SVM, hinge loss, soft margin SVM equation)"}
verified: false
---
# Soft-margin SVM: the hinge loss and training by subgradient descent

The math deck admits that real data is rarely linearly separable. Its soft-margin SVM lets the model misclassify some points, and
charges a penalty for each one. The penalty is the **hinge loss**. This lesson computes it, shows its effect on the reptile data, and
trains an SVM with a dozen lines of NumPy.

## The hinge loss

For a point with label y ∈ {+1, −1} and score f(x) = w·x + b:

  hinge(x, y) = max(0, 1 − y·f(x)).

The quantity y·f(x) is positive when the point is on its correct side, and at least 1 when it is also outside the margin. The deck
works through three points with w = (−0.5, 0.5) and b = 0.5. The table shows them with two more cases:

| case | example y, f(x) | y·f(x) | hinge |
|:--|:--|--:|--:|
| correct, outside the margin (deck point 1, at (5, 1)) | −1, −1.5 | 1.5 | 0 |
| correct, but inside the margin (deck point 3, at (3, 2.5)) | +1, 0.25 | 0.25 | 0.75 |
| on the margin | +1, 1.0 | 1.0 | 0 |
| misclassified | −1, 0.4 | −0.4 | 1.4 |
| badly misclassified (deck point 2, at (6, 2)) | +1, −1.5 | −1.5 | 2.5 |

**The deck's numbers differ, because its sign for b changes.** Its boundary slides use w·x + b with b = 0.5. Its hinge slides use
w·x − b with the same b = 0.5, which is a different line. So it gets 0, 1.75 and 3.5 for points 1, 3 and 2. The 1.75 contradicts the
slide's own text: a correctly classified point inside the margin must cost less than 1. Either sign convention works, but keep one.

The deck also says that the hinge loss penalises a misclassified point more when it is *closer* to the boundary. It is the other way
round: the loss grows with the distance on the wrong side.

Correct points beyond the kerb cost nothing. A point inside the street costs a little, even when it is classified correctly. A
misclassified point costs more than 1, and the cost grows linearly with how far it is on the wrong side. Compare log loss from week 11:
it never reaches exactly zero, so every point keeps pulling a little. The hinge loss is exactly zero for comfortable points, which is
why only the support vectors shape an SVM.

## The soft-margin objective

The soft-margin SVM adds the hinge losses to the hard-margin objective:

  minimise ½‖w‖² + C Σᵢ max(0, 1 − yᵢ(w·xᵢ + b)).

The first term wants a wide street. The second wants few violations. **C** sets the exchange rate. A large C makes violations
expensive and approaches the hard margin. A small C buys a wider street at the cost of some points inside it.

The deck writes the objective as (1/n) Σ hinge + C‖w‖². There C multiplies the *other* term, so it works in the opposite direction: a
large C gives a wide street. The two forms agree when C_deck = 1/(2n·C). This lesson uses scikit-learn's form. Check which form a
source uses before you read its advice on C.

## One outlier

Add a seventh animal to the reptile data: (8, 6), labelled alligator, which sits among the crocodiles' sizes. The data is still
separable, but only just. Fit linear SVMs with different C:

| C | w | b | margin 2/‖w‖ | support vectors | total hinge |
|--:|:--|--:|--:|--:|--:|
| 10⁶ (hard) | (−0.20, 0.60) | −1.00 | 3.16 | 2 | 0 |
| 1 | (−0.20, 0.60) | −1.00 | 3.16 | 2 | 0 |
| 0.1 | (−0.137, 0.329) | −0.70 | 5.61 | 4 | 0.88 |
| 0.01 | (−0.12, 0.12) | 0.52 | 11.79 | 6 | 3.12 |

Without the outlier, the hard margin was 6.36 (lesson 2). One point halves it and tilts the boundary. At C = 0.01 the boundary is
parallel to the original one again, w ∝ (−1, 1), and the street is wide. The price is that the outlier and all three crocodiles sit
inside the street, with hinge losses 0.72, 0.80, 0.68 and 0.92. Every point is still on its correct side, so the training accuracy is
100% in every row. Which C is right cannot be told from training accuracy. It is chosen by cross-validation, as in week 14.

## Training it yourself

The hinge loss has a corner at y·f(x) = 1, so it has no derivative there. A **subgradient** works instead: use the slope of whichever
straight piece applies. For a point with y·f(x) < 1, the hinge term contributes −y·x to the gradient of w and −y to the gradient of b.
Points with y·f(x) ≥ 1 contribute nothing.

```python
import numpy as np

X = np.array([[3, 7], [4, 8], [2, 6], [9, 3], [9, 2], [7, 2], [8, 6]], float)
y = np.array([1, 1, 1, -1, -1, -1, 1])


def train_svm(X, y, C=1.0, lr=0.001, epochs=20000):
    w, b = np.zeros(X.shape[1]), 0.0
    for _ in range(epochs):
        act = y * (X @ w + b) < 1                     # points with non-zero hinge
        grad_w = w - C * (y[act, None] * X[act]).sum(axis=0)
        grad_b = -C * y[act].sum()
        w -= lr * grad_w
        b -= lr * grad_b
    return w, b
```

The results are worth reading closely. The objective is ½‖w‖² + C·Σhinge:

| C | method | w | b | objective |
|--:|:--|:--|--:|--:|
| 1 | scikit-learn `SVC` | (−0.200, 0.600) | −1.000 | 0.2000 |
| 1 | 20 000 steps | (−0.273, 0.592) | −0.368 | 0.2126 |
| 1 | 200 000 steps | (−0.207, 0.598) | −0.934 | 0.2016 |
| 0.01 | scikit-learn `SVC` | (−0.120, 0.120) | 0.520 | 0.0456 |
| 0.01 | 200 000 steps | (−0.118, 0.124) | 0.477 | 0.0456 |

Subgradient descent classifies every training point correctly but approaches the optimum slowly: after 20 000 steps the objective is
still 6% above it. The bias converges slowest, because only the hinge term moves it. `SVC` solves the dual quadratic programme
directly and lands on the exact answer. Subgradient descent still matters: it is how SVM-style losses are trained on data too large
for a quadratic solver, and `SGDClassifier(loss="hinge")` uses it.

## Common mistakes

- Thinking a correctly classified point has zero hinge loss. Inside the street it does not.
- Choosing C by training accuracy. Here every C gives 100%.
- Stopping subgradient descent when the predictions stop changing. The objective can still be far from its minimum.
