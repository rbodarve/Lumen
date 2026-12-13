---
id: w06-01-neurons-layers
title: "Neurons, layers and activations"
week: 6
order: 1
minutes: 45
objectives:
  - describe a neuron as a weighted sum plus bias followed by an activation
  - stack neurons into layers and layers into a multilayer perceptron (MLP), with the matrix shapes
  - explain why non-linear activations are essential, using XOR
  - compare ReLU, sigmoid, tanh and GELU
  - count a network's parameters
sources:
  - {id: yt-3b1b-what-is-a-neural-network, scope: "Whole video: neurons as numbers, layers, weights and biases, sigmoid vs ReLU"}
  - {id: lilog-dl-overview, scope: "Why does deep learning work now?", page: 1}
  - {id: mml-book, scope: "5.6 Backpropagation and Automatic Differentiation (deep networks as function composition)", page: 165}
verified: true
---
# Neurons, layers and activations

Every LLM is, at heart, a very large neural network. This week you build one from its parts: first in
NumPy, so nothing is hidden, then in PyTorch, the library used to build and train almost all modern models.
You already know the pieces: week 3's layer $XW + b$, week 4's gradients and softmax, and week 5's
train/validation discipline.

## One neuron

A neuron takes inputs $x_1..x_n$, computes a weighted sum plus a bias, and passes it through an
**activation function** $\phi$:

$$a = \phi(w_1x_1 + \dots + w_nx_n + b) = \phi(\mathbf{w}\cdot\mathbf{x} + b)$$

With $\phi$ = sigmoid, that single neuron *is* logistic regression (week 5). The weights say how much
each input matters; the bias shifts the threshold.

## Layers and the MLP

A **layer** is many neurons reading the same inputs. Put each neuron's weights in a column of $W$ and a
whole batch of examples in the rows of $X$, and the layer is one matrix multiplication:

$$H = \phi(XW + \mathbf{b}) \qquad X: (n, d_\text{in}),\; W: (d_\text{in}, d_\text{out}),\; \mathbf{b}: (d_\text{out},),\; H: (n, d_\text{out})$$

(The bias broadcasts across rows, week 3.) A **multilayer perceptron (MLP)** stacks layers: each layer's
output is the next layer's input. The layers in the middle are **hidden layers**; the last produces the
output, often raw scores (**logits**) that softmax turns into probabilities.

```python
import numpy as np

def relu(z):
    return np.maximum(0, z)

rng = np.random.default_rng(0)
X = rng.normal(size=(5, 4))                                   # 5 examples, 4 features
W1, b1 = rng.normal(size=(4, 8)) * 0.5, np.zeros(8)           # layer 1: 4 -> 8
W2, b2 = rng.normal(size=(8, 3)) * 0.5, np.zeros(3)           # layer 2: 8 -> 3 classes

H = relu(X @ W1 + b1)          # (5, 8) hidden activations
logits = H @ W2 + b2           # (5, 3) one score per class; no activation on the last layer
```

**Counting parameters:** a layer from $d_\text{in}$ to $d_\text{out}$ has $d_\text{in} \cdot d_\text{out}$ weights and
$d_\text{out}$ biases. A classic 784 → 128 → 10 digit classifier has $784 \cdot 128 + 128 + 128 \cdot 10 + 10 = 101{,}770$
parameters. An "8B" LLM has 8 billion of them, mostly inside exactly this kind of layer.

## Why the activation must be non-linear

Without $\phi$, two layers collapse into one: $(XW_1)W_2 = X(W_1W_2)$, a single linear map. However many
layers you stack, a purely linear network can only draw straight decision boundaries.

The classic example is **XOR**: output 1 when exactly one of two inputs is 1.

| $x_1$ | $x_2$ | XOR |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

No single line separates the 1s from the 0s, so no linear model (including logistic regression) can
compute it. One hidden layer of two ReLU neurons can: $h_1 = \text{ReLU}(x_1 + x_2)$,
$h_2 = \text{ReLU}(x_1 + x_2 - 1)$, output $= h_1 - 2h_2$. Check the four rows yourself (it's exercise 3).
The hidden layer bends the input space so that a straight line *can* separate the classes.

More generally, the **universal approximation theorem** says one wide enough hidden layer can approximate
any continuous function on a bounded region as closely as you like. In practice, *deep* networks (many layers) learn the same functions with far
fewer parameters, building features on features.

## Activation functions

| Name | Formula | Range | Notes |
|---|---|---|---|
| sigmoid | $\frac{1}{1 + e^{-z}}$ | (0, 1) | for probabilities of yes/no outputs; saturates (gradient ≈ 0) for large $\lvert z \rvert$ |
| tanh | $\frac{e^z - e^{-z}}{e^z + e^{-z}}$ | (-1, 1) | zero-centred sigmoid; also saturates |
| **ReLU** | $\max(0, z)$ | [0, ∞) | the default in hidden layers: cheap, doesn't saturate for $z > 0$ |
| GELU / SiLU | smooth versions of ReLU | small negative dip (min about -0.17 / -0.28), then like ReLU | used in transformers (GPT-2 used GELU; Llama uses SiLU inside SwiGLU) |

Saturation matters because gradients get multiplied layer by layer during training (next lesson). A
sigmoid's derivative is at most 0.25, so a stack of them shrinks gradients towards zero: the **vanishing
gradient** problem that held deep learning back until ReLU, better initialisation and normalisation
arrived. Lilian Weng's overview lists those advances, plus big datasets and GPUs, as why deep learning
started working in the 2010s.

## Summary

- Neuron: $\phi(\mathbf{w}\cdot\mathbf{x} + b)$. Layer: $\phi(XW + \mathbf{b})$, with shapes $(n, d_\text{in}) \to (n, d_\text{out})$.
- An MLP stacks layers; the last layer outputs logits (no activation), and softmax turns them into probabilities.
- Parameters per layer: $d_\text{in} d_\text{out} + d_\text{out}$.
- Without non-linear activations, any stack of layers is one linear map; XOR needs a hidden layer.
- ReLU is the default in hidden layers; GELU/SiLU in transformers; sigmoid/tanh saturate, which causes vanishing gradients.

**Watch / read next:** 3Blue1Brown's "But what is a neural network?" (online); Lilian Weng's "An Overview of Deep Learning for Curious People" (the first section).
