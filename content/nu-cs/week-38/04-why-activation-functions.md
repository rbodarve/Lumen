---
id: w38-04-why-activation-functions
title: "Why networks need activation functions"
week: 38
order: 4
minutes: 30
objectives:
  - separate a neuron's weighted sum from its activation function
  - prove that stacked linear layers collapse into one linear layer
  - write ReLU, sigmoid and tanh, and show that tanh is a scaled and shifted sigmoid
  - judge the deck's description of activations "deciding whether a neuron fires"
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Activation Functions.pdf (what an activation function is, why it is used, ReLU, sigmoid, tanh)"}
verified: false
---
# Why networks need activation functions

The Deep Learning course opens with a short deck on activation functions. It defines them, then describes four: ReLU, sigmoid, tanh and softmax. This lesson and the next two fill in what the deck leaves implicit: why a network needs them at all, how their gradients behave in training, and how softmax turns scores into probabilities.

## Weighted sum, then activation

The deck says an activation function "calculates the output of the node based on its individual inputs and their weights". That merges two steps. A neuron first computes a **weighted sum**, also called the pre-activation:

```text
z = w1*x1 + w2*x2 + ... + wn*xn + b
```

Then it applies the **activation function** g to that one number: the output is a = g(z). The weights belong to the first step. The activation function never sees the inputs or the weights separately; it sees only z. The deck's own diagrams keep the steps apart: each hidden node first gets z1 = w11·x1 + b11, then h1 = σ(z1). In PyTorch the two steps are two separate modules, for example `nn.Linear(3, 4)` followed by `nn.ReLU()`.

## Why not leave the activation out?

Suppose every layer were only a weighted sum. A two-layer network computes

```text
h = W1 x + b1
y = W2 h + b2 = (W2 W1) x + (W2 b1 + b2)
```

The product W2 W1 is just another matrix, and W2 b1 + b2 is just another vector. So two linear layers compute exactly what one linear layer with W = W2 W1 and b = W2 b1 + b2 computes. By induction, a hundred linear layers do no more than one. Depth adds nothing without a non-linear step between layers. The exercise checks this numerically.

That is the deck's "non-linear transformation" point, made precise. A non-linear g between the layers breaks the collapse. With it, networks can approximate curved decision boundaries and functions that no single linear map can represent.

## The three hidden-layer functions

| Function | Formula | Output range |
|---|---|---|
| ReLU | max(0, z) | [0, ∞) |
| sigmoid | σ(z) = 1 / (1 + e^(−z)) | (0, 1) |
| tanh | (e^z − e^(−z)) / (e^z + e^(−z)) | (−1, 1) |

The deck calls tanh "basically a scaled and shifted sigmoid", and writes it as 2 / (1 + e^(−2x)) − 1. That is exactly true:

```text
tanh(z) = 2·σ(2z) − 1
```

Stretch the sigmoid's input by 2, its output by 2, and move it down by 1. The practical difference is that tanh is centred on zero, so its outputs are as often negative as positive. That tends to make the next layer's training easier than with sigmoid, whose outputs are always positive.

ReLU is the deck's recommended default for hidden layers, and that is still the standard advice. It is cheap, and lesson 05 shows why its gradient behaves better than sigmoid's in deep networks. Modern architectures also use smooth relatives such as GELU and SiLU; transformer language models mostly use these.

## "Deciding whether a neuron is activated"

The deck says activation functions "decide whether a neuron should be activated or not", and that for sigmoid "the more positive the input, the more our neuron will be activated". This is a metaphor from biological neurons, which fire or stay silent.

For ReLU the metaphor almost fits: negative z gives exactly 0, positive z passes through. For sigmoid and tanh it does not. They never output exactly 0 or 1; they give a graded value for every input. Nothing is "decided". It is safer to think of an activation function as a fixed non-linear curve that each pre-activation passes through.

## Output layers are a separate choice

The deck mixes hidden-layer and output-layer advice in one list. They are separate decisions:

- **Hidden layers**: the activation's job is non-linearity and good gradients. ReLU or a relative.
- **Output layer**: the activation's job is to put the output in the range the task needs. Sigmoid for one probability (binary or multi-label), softmax for one distribution over classes (lesson 06), and **no activation** for regression, where the output can be any real number.

Three slides need correcting here:

- The "When to use TanH?" slide repeats the sigmoid slide word for word: "used in the last layer for binary classification problems". That fits sigmoid, not tanh. A tanh output lies between −1 and 1, so it is not a probability.
- The sigmoid slide says it "outputs a probability". It outputs a number between 0 and 1. That number acts as a probability only when training makes it one, for example with a cross-entropy loss.
- The deck's ReLU worked example applies ReLU at the output node as well: p̂ = max(0, z3). With input 0, the hidden values are h1 = max(0, −0.85) = 0 and h2 = max(0, 0) = 0, so z3 = −16 and p̂ = 0. An output ReLU suits a target that cannot be negative. But every input with z3 < 0 then predicts exactly 0, and the gradient there is zero (lesson 05).

## Summary

- A neuron computes z = w·x + b, then a = g(z).
- Without non-linear activations, any stack of layers equals one linear layer.
- ReLU = max(0, z); tanh(z) = 2σ(2z) − 1 and is zero-centred.
- "Deciding whether to fire" is a metaphor; sigmoid and tanh are graded.
- Hidden and output activations are chosen for different reasons.
