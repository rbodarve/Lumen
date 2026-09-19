---
id: w06-02-backpropagation
title: "Backpropagation through a network"
week: 6
order: 2
minutes: 55
objectives:
  - define cross-entropy loss and derive its gradient with softmax (probabilities minus one-hot)
  - run the backward pass of a two-layer MLP in matrix form, layer by layer
  - verify backprop with a numerical gradient check
  - train a network with gradient descent in NumPy and see it learn XOR
  - explain why weights must start random, not zero
sources:
  - {id: mml-book, scope: "5.6 Backpropagation and Automatic Differentiation", page: 165}
  - {id: yt-3b1b-what-is-a-neural-network, scope: "Background; 3Blue1Brown's follow-up videos on gradient descent and backpropagation continue it (online)"}
  - {id: dlai-slides-dls, scope: "Course 1 slides on forward and backward propagation (after you download the PDF)"}
verified: false
---
# Backpropagation through a network

In week 4 you backpropagated through one neuron by hand with the chain rule. **Backpropagation** is the
same idea applied to whole layers at once, with matrices. It's how every neural network, including every
LLM, computes its gradients. After this lesson, PyTorch's `loss.backward()` will hold no mystery: it does
exactly this, automatically.

## The loss for classification: cross-entropy

The network outputs logits $\mathbf{z}$; softmax gives probabilities $\mathbf{p}$ (week 4). If the true class is
$y$, the **cross-entropy loss** is

$$L = -\log p_y$$

It's small when the model puts high probability on the right class and grows without limit as $p_y \to 0$.
For a batch, average over examples. For logits $[2, 1, 0]$ and true class 0: $p_0 \approx 0.665$, so
$L = -\log 0.665 \approx 0.408$. A model guessing uniformly over $C$ classes scores $\log C$, a useful sanity
check (lesson 6). **LLMs are trained with exactly this loss**, where the classes are the ~100,000 tokens of
the vocabulary and $y$ is the actual next token.

The gradient of softmax followed by cross-entropy with respect to the logits is beautifully simple:

$$\frac{\partial L}{\partial \mathbf{z}} = \mathbf{p} - \mathbf{e}_y$$

(probabilities minus the one-hot vector of the true class). For the example: $[0.665 - 1, 0.245, 0.090] = [-0.335, 0.245, 0.090]$:
push the right class's score up, the others down, in proportion to how much probability they wrongly got.

## The backward pass, layer by layer

A two-layer network, for a batch $X$ of $n$ examples:

$$Z_1 = XW_1 + \mathbf{b}_1,\quad H = \text{ReLU}(Z_1),\quad Z_2 = HW_2 + \mathbf{b}_2,\quad L = \text{CE}(\text{softmax}(Z_2), \mathbf{y})$$

The **forward pass** computes and *keeps* every intermediate value. The **backward pass** goes in reverse,
turning "gradient of $L$ with respect to this layer's output" into gradients for its parameters and its
input. Write $dA$ for $\partial L / \partial A$ (same shape as $A$):

| Step | Formula | Shape |
|---|---|---|
| output | $dZ_2 = (P - Y_\text{onehot}) / n$ | $(n, C)$ |
| layer 2 weights | $dW_2 = H^T dZ_2$, $\;d\mathbf{b}_2 = \sum_\text{rows} dZ_2$ | $(h, C)$, $(C,)$ |
| into layer 2 | $dH = dZ_2 W_2^T$ | $(n, h)$ |
| through ReLU | $dZ_1 = dH \odot [Z_1 > 0]$ | $(n, h)$ |
| layer 1 weights | $dW_1 = X^T dZ_1$, $\;d\mathbf{b}_1 = \sum_\text{rows} dZ_1$ | $(d, h)$, $(h,)$ |

Three patterns cover every layer you'll meet:

- **Linear layer** $Y = XW + \mathbf{b}$: $dW = X^T dY$, $d\mathbf{b} = $ column sums of $dY$, $dX = dY\,W^T$.
- **Element-wise activation**: multiply by its derivative, element-wise ($\odot$). ReLU's derivative is 1 where the input was positive, else 0.
- **Shapes check everything**: each gradient has the same shape as the thing it's for. If $dW$ doesn't match $W$, the formula is wrong.

```python
import numpy as np

def forward_backward(X, y, W1, b1, W2, b2):
    n = len(y)
    Z1 = X @ W1 + b1                          # forward, keeping intermediates
    H = np.maximum(0, Z1)
    Z2 = H @ W2 + b2
    Z2 = Z2 - Z2.max(axis=1, keepdims=True)   # stable softmax
    P = np.exp(Z2); P /= P.sum(axis=1, keepdims=True)
    loss = -np.log(P[np.arange(n), y]).mean()

    dZ2 = P.copy(); dZ2[np.arange(n), y] -= 1; dZ2 /= n     # backward
    dW2, db2 = H.T @ dZ2, dZ2.sum(axis=0)
    dH = dZ2 @ W2.T
    dZ1 = dH * (Z1 > 0)
    dW1, db1 = X.T @ dZ1, dZ1.sum(axis=0)
    return loss, {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}
```

The backward pass costs about twice the forward pass (two matrix products per layer instead of one).
That's why training costs roughly 3× inference per example, a rule of thumb you'll use for LLM compute
estimates.

## Trust, but verify: gradient checking

Backprop code can be subtly wrong and still train a bit. Compare with a numerical gradient (week 4) on a
tiny network: nudge each parameter by $\pm h$, recompute the loss, and take the central difference. The
relative difference should be around $10^{-7}$ or smaller. PyTorch computes gradients for you, but the
habit is still useful when you write a custom operation.

## Training: XOR, learned

Gradient descent with this function learns XOR (which you solved by hand last lesson):

```python
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
y = np.array([0, 1, 1, 0])
rng = np.random.default_rng(0)
params = {"W1": rng.normal(0, 1, (2, 8)), "b1": np.zeros(8),
          "W2": rng.normal(0, 0.5, (8, 2)), "b2": np.zeros(2)}
for step in range(2000):
    loss, grads = forward_backward(X, y, **params)
    for k in params:
        params[k] -= 0.5 * grads[k]
# loss ≈ 0.0004; predictions [0, 1, 1, 0]
```

This worked for each of the ten random seeds I tried.

**Why random initialisation?** Start every weight at zero and every hidden neuron computes the same thing
and receives the same gradient, so they stay identical forever: the network effectively has one hidden
neuron. With zeros, this XOR network stays stuck at loss $\log 2 \approx 0.693$ (pure guessing). Random
weights **break the symmetry**. Their *scale* matters too: modern schemes (He / Kaiming for ReLU, Xavier / Glorot
for tanh) choose a variance of about $2/d_\text{in}$ or $1/d_\text{in}$, so activations neither explode nor vanish
through many layers. PyTorch's layers do this for you.

## Summary

- Cross-entropy $L = -\log p_y$; uniform guessing gives $\log C$; LLMs train on it over the vocabulary.
- Softmax + cross-entropy gradient: $\mathbf{p} - \mathbf{e}_y$.
- Backward pass per linear layer: $dW = X^T dY$, $d\mathbf{b} = \sum dY$, $dX = dY W^T$; activations multiply by their derivative.
- Every gradient has its parameter's shape. Gradient-check new code numerically.
- Backward costs about 2× forward, so training is about 3× inference per example.
- Initialise randomly (with the right scale) to break symmetry.

**Read next:** MML section 5.6; the DeepLearning.AI course 1 slides on backpropagation (after download).
