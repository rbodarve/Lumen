---
id: w05-06-deep-networks
title: "Deep networks: many layers, one loop"
week: 5
order: 6
minutes: 45
objectives:
  - give the shapes of all parameters of an L-layer network
  - write forward and backward propagation as one loop over the layers
  - explain why depth helps, with the parity example
  - tell parameters from hyperparameters
sources:
  - {id: dlai-slides-dls, scope: "C1_W4.pdf p. 2-12 (deep L-layer networks, shapes, why deep), p. 13-18 (building blocks), p. 19-23 (hyperparameters, the brain)"}
verified: false
---
# Deep networks: many layers, one loop

A network with one hidden layer is "shallow". A network with many hidden layers is "deep". Nothing new is needed for depth. The
forward and backward steps of the last two lessons repeat once for each layer.

## Notation

- $L$ is the number of layers. The input does not count. Logistic regression has $L = 1$, the network of lesson 5 has $L = 2$.
- $n^{[l]}$ is the number of neurons in layer $l$. $n^{[0]}$ is the number of input features.
- $A^{[0]} = X$, and $A^{[L]} = \hat{Y}$.

The shapes follow from one rule: layer $l$ turns $n^{[l-1]}$ numbers into $n^{[l]}$ numbers.

| Quantity | Shape |
|---|---|
| $W^{[l]}$ | $(n^{[l]},\ n^{[l-1]})$ |
| $b^{[l]}$ | $(n^{[l]},\ 1)$ |
| $Z^{[l]}$ and $A^{[l]}$ | $(n^{[l]},\ m)$ |

A network for 28×28 images with 10 classes, sizes $(784, 128, 64, 10)$, has these parameters:

| Layer | $W$ | $b$ | Parameters |
|---|---|---|---|
| 1 | (128, 784) | (128, 1) | 100,480 |
| 2 | (64, 128) | (64, 1) | 8,256 |
| 3 | (10, 64) | (10, 1) | 650 |
| | | **total** | **109,386** |

Most of the parameters are in the first layer, because it touches every input pixel.

## One loop forward, one loop back

Each layer has two functions (C1_W4.pdf p. 14):

```
forward:   A[l-1]  --(W[l], b[l])-->  A[l]     and keep (A[l-1], Z[l]) in the cache
backward:  dA[l]   --(cache, W[l])-->  dA[l-1], dW[l], db[l]
```

The whole network is a chain of these blocks:

```
X=A0 -> [layer 1] -> A1 -> [layer 2] -> ... -> [layer L] -> AL -> loss
          |                  |                    |
        cache 1            cache 2              cache L
          |                  |                    |
dW1 <- [back 1] <- dA1 <- [back 2] <- ... <- [back L] <- dAL
```

In code, the forward pass is a `for` loop over the layers. Here the hidden layers use the ReLU and the output uses the sigmoid:

```python
import numpy as np

def deep_forward(X, params):
    A, caches = X, []
    for l, (W, b) in enumerate(params, start=1):
        Z = W @ A + b
        caches.append((A, Z))
        A = 1 / (1 + np.exp(-Z)) if l == len(params) else np.maximum(0, Z)
    return A, caches
```

The backward pass is the same loop in reverse. It starts with $dZ^{[L]} = A^{[L]} - Y$. Each step uses the three moves of lesson 5:
$dW = dZ\, A_{\text{prev}}^T / m$, $db$ = mean of $dZ$, and $dZ_{\text{prev}} = W^T dZ \odot g'(Z_{\text{prev}})$.

You may need a loop over the **layers**. You do not need a loop over the **examples**: the matrices handle all $m$ of them at once.

## Why depth helps

**Features build on features.** The slides show a face detector. The first layer finds edges. The next layers combine edges into parts,
such as eyes and noses. The last layers combine parts into faces. Speech works the same way: sound pieces, then phonemes, then words.
Each layer reuses what the layer before it computed.

**Some functions need exponentially more neurons in a shallow network** (C1_W4.pdf p. 12). Take the parity of $n$ bits: is the number of
ones odd? A deep network can compute it as a tree of two-input XORs. The tree has $n - 1$ XORs in about $\log_2 n$ levels. A network with
one hidden layer must, in the classic construction, spend one neuron on each input pattern with odd parity. There are $2^{n-1}$ of them.

| n bits | Deep: XOR units | Shallow: hidden neurons |
|---|---|---|
| 4 | 3 | 8 |
| 16 | 15 | 32,768 |
| 32 | 31 | about 2 billion |

This argument comes from circuit theory. It shows that depth **can** save a lot. It does not prove that every real problem needs depth.
In practice, try the simplest model first. Logistic regression, then one or two hidden layers. Make the network deeper when the
dev error says that the model is too weak (high bias, week 4).

## Parameters and hyperparameters

**Parameters** are learned by gradient descent: the $W^{[l]}$ and $b^{[l]}$.

**Hyperparameters** are choices you make before training, and they control what the parameters become:

- the learning rate $\alpha$
- the number of iterations
- the number of hidden layers $L$
- the number of neurons $n^{[l]}$ in each layer
- the activation functions
- the regularization strength $\lambda$ (week 4)
- the mini-batch size and the momentum (lesson 8)

There is no formula for good values. Deep learning is an **empirical** cycle: have an idea, write the code, run the experiment, look at
the cost and the dev error, change one hyperparameter. The best values also drift. A new dataset or new hardware can change them, so
test them again from time to time.

## Is it like the brain?

The slides answer this honestly (C1_W4.pdf p. 22-23): only a little. One artificial neuron is a weighted sum and a curve. A biological
neuron is far more complex, and nobody knows whether the brain learns with anything like backpropagation. The analogy helps to sell
the field. It does not help to build networks.

## Summary

- $W^{[l]}$ has the shape $(n^{[l]}, n^{[l-1]})$. $b^{[l]}$ has the shape $(n^{[l]}, 1)$.
- Forward: a loop over the layers that keeps $(A^{[l-1]}, Z^{[l]})$ in a cache. Backward: the same loop in reverse.
- Loop over layers, never over examples.
- Depth lets features build on features. For some functions, such as parity, a shallow network needs exponentially more neurons.
- Parameters are learned. Hyperparameters are chosen by experiment.
