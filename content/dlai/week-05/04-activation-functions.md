---
id: w05-04-activation-functions
title: "Activation functions"
week: 5
order: 4
minutes: 40
objectives:
  - show that a network without activation functions is a linear model
  - compare the sigmoid, tanh, ReLU and leaky ReLU
  - compute their derivatives
  - choose the function for the output layer from the target
sources:
  - {id: dlai-slides-dls, scope: "C1_W3.pdf p. 17-25 (activation functions, why non-linear, derivatives)"}
verified: false
---
# Activation functions

Between two matrix products, each neuron applies a simple curve. Without this curve, a network with 100 layers is no better than a
straight line. The choice of the curve also decides how well the network trains.

## Why the curve is necessary

Build a network without activation functions, so that a = z. Take these two layers:

$$W^{[1]} = \begin{bmatrix} 1 & 2 \\ 3 & -1 \end{bmatrix} \quad b^{[1]} = \begin{bmatrix} 1 \\ 0 \end{bmatrix} \quad
W^{[2]} = \begin{bmatrix} 2 & 1 \end{bmatrix} \quad b^{[2]} = -1$$

Insert the first layer into the second:

$$\hat{y} = W^{[2]}(W^{[1]}x + b^{[1]}) + b^{[2]} = W^{[2]}W^{[1]}\,x + (W^{[2]}b^{[1]} + b^{[2]}) = 5x_1 + 3x_2 + 1$$

The two layers have 9 parameters. But they can do no more than one neuron with 3 parameters. The same happens with any number of layers:
a product of matrices is again one matrix.

The activation function stops this. It does not need to be complicated. The single bend of the ReLU is enough.

## Four functions

| Name | Formula | Output range | Derivative, with a = g(z) |
|---|---|---|---|
| Sigmoid | $1 / (1 + e^{-z})$ | 0 to 1 | $a(1 - a)$ |
| Tanh | $(e^z - e^{-z}) / (e^z + e^{-z})$ | −1 to 1 | $1 - a^2$ |
| ReLU | $\max(0, z)$ | 0 and up | 0 for z < 0, 1 for z > 0 |
| Leaky ReLU | $\max(0.01z, z)$ | all numbers | 0.01 for z < 0, 1 for z > 0 |

The derivatives of the sigmoid and of tanh need only a. Forward propagation has already computed it, so the derivative costs almost
nothing.

The ReLU has a corner at 0 and no derivative there. In practice a program uses 0 or 1. Both work, because z is almost never exactly 0.
PyTorch uses 0.

## The problem with flat ends

Training multiplies by these derivatives on the way back through the network (next lesson). So their size matters:

| z | −5 | −2 | 0 | 2 | 5 |
|---|---|---|---|---|---|
| Sigmoid: derivative | 0.0066 | 0.105 | **0.25** | 0.105 | 0.0066 |
| Tanh: derivative | 0.0002 | 0.071 | **1** | 0.071 | 0.0002 |
| ReLU: derivative | 0 | 0 | 0 or 1 | 1 | 1 |

At both ends the sigmoid and tanh are flat. Such a neuron is **saturated**: a change of its weights changes almost nothing, so it learns
very slowly.

The sigmoid has a second problem. Its best derivative is only 0.25. Through 10 layers, the sigmoid factors alone shrink the signal to at
most 0.25¹⁰, about one millionth. The first layers then hardly learn. This is the **vanishing gradient**. The weights also matter, and a later
lesson returns to this.

The ReLU has the derivative 1 on its whole positive side. An active neuron passes the signal on without loss. It is also cheap to compute.

## The weak point of the ReLU

A negative z gives the output 0 **and** the derivative 0. For this example, the neuron does not learn. Usually other examples make it
active, and this is fine. But if z is negative for **all** examples, the neuron never changes again. This is a **dead** neuron. A common cause
is a learning rate that is too high.

Compute the share of silent neurons if you suspect it:

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(20, 1000))                       # 20 features, 1000 examples
W = rng.normal(size=(50, 20))
for bias in (0, -15):
    A = np.maximum(0, W @ X + bias)
    dead = (A == 0).all(axis=1).mean()
    print(bias, f"{dead:.0%} of the neurons are dead")    # 0%, then 68%
```

The leaky ReLU keeps a small slope on the negative side, so a neuron can always come back. Many modern language models use smooth relatives
of the ReLU, such as GELU and SiLU. The idea is the same.

## What to choose

**In the hidden layers:** start with the ReLU. Try a relative of it if you see many dead neurons. Use tanh rather than the sigmoid if you
need a smooth function with limits. Its outputs lie around 0, and this helps the next layer, as feature scaling did in week 4.

**In the output layer:** look at the target, not at fashion.

| Target | Output function | Loss |
|---|---|---|
| Yes or no | sigmoid | log loss |
| One of several classes | softmax | log loss (cross-entropy) |
| Any number, such as a change in temperature | none (linear) | squared error |
| A number that is never negative, such as a price | none, or ReLU | squared error |

A ReLU in the output layer has a risk. If z is negative for an example, the derivative is 0 and the mistake is not corrected. Many people
therefore predict the logarithm of a price with a linear output.

If you put a ReLU in front of a sigmoid output, so that the sigmoid gets only numbers of 0 or more, the model can never say less than 50%.
So use exactly one function on the output.

## Summary

- Without activation functions, all layers together are one linear model.
- Derivatives: sigmoid $a(1-a)$, at most 0.25. Tanh $1-a^2$, at most 1. ReLU 0 or 1.
- Saturated neurons learn slowly. Many small factors make the gradient vanish.
- Use the ReLU in hidden layers. Watch for dead neurons.
- The target decides the output function.
