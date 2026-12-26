---
id: w05-07-initialization
title: "Starting well: initialization and normalized inputs"
week: 5
order: 7
minutes: 40
objectives:
  - explain why all weights may not start at the same value
  - show how signals vanish or explode through many layers
  - choose He or Xavier initialization from the activation function
  - normalize inputs with statistics from the training set only
sources:
  - {id: dlai-slides-dls, scope: "C1_W3.pdf p. 34-36 (random initialization); C2_W1.pdf p. 27-32 (normalizing inputs, vanishing and exploding gradients, weight initialization)"}
verified: false
---
# Starting well: initialization and normalized inputs

Gradient descent starts from the weights you give it. A bad start can make a network learn slowly, or not at all, even when the
code is correct. Two choices decide the start: the first weights, and the scale of the inputs.

## Why not start at zero?

In logistic regression, zero weights are fine. In a network with a hidden layer, they are not.

If all hidden neurons start with the same weights, they compute the same output. In the backward pass, they then get the same gradient.
After the update they still have the same weights. This repeats forever. This is the **symmetry problem**: the hidden layer behaves like
one neuron, however many it has.

A run with 3 tanh neurons, 2 inputs and 100 steps of gradient descent shows it:

| Start | $W^{[1]}$ after 100 steps |
|---|---|
| all 0 | all 0: nothing changed |
| all 0.3 | three equal rows, each $(-0.127,\ 1.527)$ |

With zeros, the hidden layer even stays at 0: its outputs are 0, so the output layer passes no gradient back. With equal non-zero
values, the neurons move, but together.

So the weights start **random**. Random values break the symmetry. The biases can start at 0, because the random weights already make
the neurons different.

## Small, but not too small

The first slides use `np.random.randn(n, n_prev) * 0.01` (C1_W3.pdf p. 36). The reason is saturation: with large weights, $z$ is large,
and a tanh or sigmoid neuron starts on a flat end, where it learns slowly (lesson 4).

For one hidden layer, 0.01 works. For a deep network, it does not. Each layer multiplies the signal by the weights again.

## Vanishing and exploding signals

Take a deep network without activation functions and with $W^{[l]} = 1.5\, I$ in every layer. After 50 layers, the output is
$1.5^{50} \approx 6 \times 10^{8}$ times the input. With $W^{[l]} = 0.5\, I$, it is $0.5^{50} \approx 9 \times 10^{-16}$ times
the input. The backward pass multiplies by the same matrices, so the gradients explode or vanish in the same way (C2_W1.pdf p. 31).

The fix is to choose the scale of the random weights so that the signal keeps its size from layer to layer.

## The variance rule

$z = \sum_{j=1}^{n} w_j a_j$ sums $n$ terms. If the weights are independent with variance $\text{Var}(w)$, the variance of $z$ is about
$n \cdot \text{Var}(w)$ times the variance of the inputs. To keep it at the same size, choose $\text{Var}(w) = 1/n$. The ReLU sets half
of the values to 0, and this halves the variance. So for the ReLU, use twice as much.

| Activation | Variance of the weights | Name | NumPy |
|---|---|---|---|
| ReLU | $2 / n^{[l-1]}$ | He | `rng.normal(size=(n, n_prev)) * np.sqrt(2 / n_prev)` |
| tanh | $1 / n^{[l-1]}$ | Xavier | `rng.normal(size=(n, n_prev)) * np.sqrt(1 / n_prev)` |

Some people use $2 / (n^{[l-1]} + n^{[l]})$ for tanh. It is also called Xavier initialization. It takes the backward pass into account too.

An experiment shows the difference. Push 500 examples through 50 ReLU layers with 256 neurons each, and measure the spread (standard
deviation) of the last activations. The inputs have the spread 1.

| Weights | Spread after 50 layers |
|---|---|
| `* 0.01` | $10^{-47}$: the signal is gone |
| Xavier, $\text{Var} = 1/n$ | $6 \times 10^{-8}$: the variance halved 50 times |
| He, $\text{Var} = 2/n$ | 2.1: still alive |
| `* 1.0` | $10^{53}$: overflow is near |

```python
import numpy as np

x = np.random.default_rng(0).normal(size=(256, 500))
for name, std in [("0.01", 0.01), ("Xavier", np.sqrt(1 / 256)), ("He", np.sqrt(2 / 256)), ("1.0", 1.0)]:
    a, rng = x, np.random.default_rng(1)
    for _ in range(50):
        a = np.maximum(0, rng.normal(scale=std, size=(256, 256)) @ a)
    print(name, a.std())    # about 1e-47, 6e-08, 2.1 and 1e+53
```

The right variance keeps the signal alive at the start of training. It does not guarantee this for the whole training. Other tools,
such as normalization layers and residual connections, help later.

## What PyTorch does

PyTorch does **not** use He initialization by default. An `nn.Linear` layer draws its weights uniformly from
$[-1/\sqrt{n},\ 1/\sqrt{n}]$, where $n$ is the number of inputs. This gives the variance $1 / (3n)$, which is smaller than both rules.
It works for shallow networks. For a deep ReLU network without normalization layers, set He initialization yourself:

```python
import torch.nn as nn

layer = nn.Linear(256, 256)
nn.init.kaiming_normal_(layer.weight, nonlinearity="relu")   # He: variance 2 / 256
nn.init.zeros_(layer.bias)
```

## Normalize the inputs

The weights are only half of the start. The inputs matter too. Week 4 showed that features on very different scales stretch the cost
into a long, narrow valley, where gradient descent needs a small learning rate. The same holds for networks (C2_W1.pdf p. 29).

For each feature, with the examples in the columns of $X$:

$$\mu = \tfrac{1}{m} \textstyle\sum_i x^{(i)} \qquad \sigma^2 = \tfrac{1}{m} \textstyle\sum_i (x^{(i)} - \mu)^2 \qquad
x \leftarrow (x - \mu) / \sigma$$

Two rules:

1. Compute $\mu$ and $\sigma$ on the **training set** only.
2. Use the **same** $\mu$ and $\sigma$ for the dev set, the test set and every new example later. If you compute new statistics on the
   test set, the test inputs pass through a different function from the one the network learned.

Normalized inputs also help the variance rule above: it assumes inputs of about spread 1.

## A note on the slides

C2_W1.pdf p. 28 writes the second step as $x \mathrel{/}= \sigma^2$. Dividing by the variance does not give the spread 1. Divide by
the standard deviation $\sigma$. A feature with spread 3 has the variance 9. Divided by 9, its spread becomes 1/3.

The slide also writes the variance as the mean of $x^2$. This is correct only because the mean was subtracted in the step before.

## Summary

- Equal starting weights stay equal: the symmetry problem. Start the weights random, the biases at 0.
- Through many layers, the signal and the gradient grow or shrink like a power of the weight scale.
- He for the ReLU: variance $2/n^{[l-1]}$. Xavier for tanh: variance $1/n^{[l-1]}$.
- PyTorch's default for `nn.Linear` has the variance $1/(3n)$. Set He yourself for deep ReLU networks.
- Normalize each feature with $\mu$ and $\sigma$ from the training set, and reuse them for all other data.
