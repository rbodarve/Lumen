---
id: w05-03-forward-propagation
title: "Forward propagation through a hidden layer"
week: 5
order: 3
minutes: 45
objectives:
  - compute the output of a small network by hand
  - write a layer as one matrix product
  - say what the rows and columns of W and A mean
  - show that a hidden layer solves a problem that a linear model cannot
sources:
  - {id: dlai-slides-dls, scope: "C1_W3.pdf p. 2-16 (representation, output of a network, vectorizing across examples)"}
verified: false
---
# Forward propagation through a hidden layer

To get a prediction, a network calculates layer by layer, from the input to the output. This is **forward propagation**. Each layer does
the same two steps: a matrix product plus bias, then the activation function.

## The network of this lesson

It has 2 inputs, 3 hidden neurons with the ReLU, and 1 output neuron with the sigmoid. The output is a probability.

```
 x₁ ──┬──> hidden 1 ──┐
      ├──> hidden 2 ──┼──> output ──> probability
 x₂ ──┴──> hidden 3 ──┘
```

Each hidden neuron has two weights and a bias:

| Neuron | Weights | Bias |
|---|---|---|
| 1 | 1, 1 | −1 |
| 2 | 1, −1 | 0 |
| 3 | −2, 1 | 1 |

## One example, neuron by neuron

Take the input x = (1, 2).

1. Neuron 1: 1 · 1 + 1 · 2 − 1 = 2. The ReLU keeps it: **2**.
2. Neuron 2: 1 · 1 − 1 · 2 + 0 = −1. The ReLU makes it **0**.
3. Neuron 3: −2 · 1 + 1 · 2 + 1 = 1. The ReLU keeps it: **1**.

The output neuron does **not** see x. It sees only the three activations (2, 0, 1). With the weights (1, −3, −1) and the bias −0.5:

$$z^{[2]} = 1 \cdot 2 - 3 \cdot 0 - 1 \cdot 1 - 0.5 = 0.5 \qquad \hat{y} = g(0.5) = 0.622$$

The network gives class 1 a probability of 62%.

## The same as matrices

Put the weights of each neuron in one **row** of W:

$$W^{[1]} = \begin{bmatrix} 1 & 1 \\ 1 & -1 \\ -2 & 1 \end{bmatrix} \qquad b^{[1]} = \begin{bmatrix} -1 \\ 0 \\ 1 \end{bmatrix} \qquad
W^{[2]} = \begin{bmatrix} 1 & -3 & -1 \end{bmatrix} \qquad b^{[2]} = -0.5$$

Then the whole network is four lines:

$$\begin{aligned}
z^{[1]} &= W^{[1]} x + b^{[1]} & a^{[1]} &= \text{ReLU}(z^{[1]}) \\
z^{[2]} &= W^{[2]} a^{[1]} + b^{[2]} & \hat{y} = a^{[2]} &= \text{sigmoid}(z^{[2]})
\end{aligned}$$

W has the shape (neurons of this layer, values that come in). Here $W^{[1]}$ is (3, 2) and $W^{[2]}$ is (1, 3). Remember "**to, from**": from 2
values to 3 neurons.

## All examples at once

Put the examples into the columns of X. Nothing else changes:

```python
import numpy as np

W1 = np.array([[1, 1], [1, -1], [-2, 1]])
b1 = np.array([[-1], [0], [1]])
W2 = np.array([[1, -3, -1]])
b2 = np.array([[-0.5]])
X = np.array([[1, 3, 0],
              [2, 1, 0]])          # 3 examples: (1, 2), (3, 1), (0, 0)

Z1 = W1 @ X + b1                   # (3, 3): 3 neurons, 3 examples
A1 = np.maximum(0, Z1)             # [[2 3 0] [0 2 0] [1 0 1]]
Z2 = W2 @ A1 + b2                  # [[ 0.5 -3.5 -1.5]]
A2 = 1 / (1 + np.exp(-Z2))         # [[0.622 0.029 0.182]]
```

Why may you do this? Column i of the product $W X$ is W times column i of X. The columns never mix. So the first column of every array is
exactly the calculation that you did by hand. Only $b^{[1]}$ must fit all columns, and broadcasting copies it.

**How to read A1:** a column is one example, and it holds what all neurons say about it. A row is one neuron, and it holds its answer for
all examples. Row 2 is (0, 2, 0): neuron 2 is active only for the second example.

## Shapes as a check

| Array | Shape | Here |
|---|---|---|
| $W^{[l]}$ | $(n^{[l]}, n^{[l-1]})$ | (3, 2), (1, 3) |
| $b^{[l]}$ | $(n^{[l]}, 1)$ | (3, 1), (1, 1) |
| $Z^{[l]}$, $A^{[l]}$ | $(n^{[l]}, m)$ | (3, 3), (1, 3) |

The number of examples m is never in a shape of W or b. So the same network works for 1 example and for 10,000.

## What the hidden layer buys you

Take points in two rings: class 1 is inside, class 0 is around it. No straight line separates them. A network with 8 hidden neurons can
learn it:

```python
from sklearn.datasets import make_circles
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

X, y = make_circles(400, noise=0.1, factor=0.4, random_state=0)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)

line = LogisticRegression().fit(X_train, y_train)
net = MLPClassifier((8,), solver="lbfgs", max_iter=5000, random_state=0).fit(X_train, y_train)
print(line.score(X_test, y_test), net.score(X_test, y_test))    # 0.35 0.99
```

Logistic regression is no better than guessing. The network is right for 99% of the test points. Its output neuron is still a logistic
regression. But it works on 8 learned features, and in those features a flat boundary is enough.

In week 4 you could solve such a case with the features $x_1^2$ and $x_2^2$. There you had to see the circle first. With 100 features
you cannot see it.

More neurons are not free. With 2 hidden neurons in place of 8, the same code reaches only 66%. With far too many, the network can overfit,
and the remedies from week 4 apply.

## Summary

- Forward propagation: for each layer, $Z = W A_{\text{before}} + b$ and $A = g(Z)$. It starts with $A^{[0]} = X$.
- Each row of W belongs to one neuron. The shape is (to, from).
- In A, a column is an example and a row is a neuron.
- The output layer sees only the activations of the hidden layer. It is a logistic regression on learned features.
