---
id: w47-04-mit-perceptron-and-loss
title: "MIT lecture 1: the perceptron and the loss, checked"
week: 47
order: 4
minutes: 30
objectives:
  - compute the lecture's perceptron example and draw its decision boundary
  - explain why a linear activation keeps every boundary a straight line
  - compute the lecture's binary cross-entropy and mean squared error examples
  - correct the slide that uses softmax cross-entropy for one output
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L1.pdf (pp.1-19 AI ⊃ ML ⊃ DL, 'Why now?' timeline; pp.20-35 the perceptron ŷ = g(w0 + XᵀW), sigmoid, tanh and ReLU with their derivatives, linear activations give linear boundaries, worked example w0 = 1, W = [3, −2], input [−1, 2]; pp.36-46 dense layer from scratch, multi-output and deep networks; pp.47-55 'Will I pass this class?' example, empirical loss, binary cross-entropy code, mean squared error code)"}
verified: false
---
# MIT lecture 1: the perceptron and the loss, checked

MIT 6.S191's first lecture (dated 8 January 2024) runs from one neuron to a trained network in about 100 slides. You already know every idea in it from weeks 38–42. This lesson is a review: it recomputes the lecture's numbers and corrects two code slides.

## The perceptron

The lecture writes one neuron as ŷ = g(w0 + XᵀW): a weighted sum of the inputs plus a bias w0, passed through a nonlinear activation g. The slides show three choices of g with their derivatives (week 38, lessons 4 and 5):

| g | g′ | largest g′ |
|---|---|---|
| sigmoid σ(z) | σ(z)(1 − σ(z)) | 0.25 at z = 0 |
| tanh(z) | 1 − tanh²(z) | 1 at z = 0 |
| ReLU max(0, z) | 0 for z < 0, 1 for z > 0 | 1 |

The worked example uses w0 = 1 and W = (3, −2). For the input x = (−1, 2):

z = 1 + 3·(−1) + (−2)·2 = −6, and ŷ = σ(−6) ≈ 0.0025.

The slide rounds this to 0.002. The set of points where z = 0 is the line 1 + 3x1 − 2x2 = 0. Points on one side have z > 0 and ŷ > 0.5. Points on the other side have z < 0 and ŷ < 0.5. The activation only changes how fast ŷ moves from 0 to 1. It does not move the boundary.

This is the slides' point about **linear activations**. A stack of linear layers is one linear map, W2(W1x) = (W2W1)x. So without a nonlinear g, any depth draws only straight boundaries (week 38, lesson 4).

## From one neuron to a network

The "dense layer from scratch" slide stores W with shape [input_dim, output_dim] and b with shape [1, output_dim]. The layer computes z = xW + b with x as a row vector. This matches the Keras convention; PyTorch's `nn.Linear` stores the transpose, [out, in], and computes xWᵀ + b. Parameter counts follow as in week 39, lesson 1: input_dim · output_dim + output_dim per layer.

## The "Will I pass?" loss

The running example has two inputs: x1 = lectures attended, x2 = hours spent on the final project. An untrained network predicts 0.1 for a student who passed (y = 1). The **loss** measures that error, and the **empirical loss** averages it over the data set.

The slide's batch has three students: predictions f = (0.1, 0.8, 0.6) and labels y = (1, 0, 1). **Binary cross-entropy** is

J = −(1/n) Σ [y log f + (1 − y) log(1 − f)] = (2.303 + 1.609 + 0.511) / 3 ≈ 1.474.

The middle student failed, so that term is −log(1 − 0.8) = 1.609.

For a real-valued output, the lecture switches to grades. With predictions (30, 80, 85) and true grades (90, 20, 95), the **mean squared error** is (60² + 60² + 10²)/3 = 7,300/3 ≈ 2,433.

## Two code-slide corrections

1. **The cross-entropy call does not fit one output.** The binary cross-entropy slide uses `tf.nn.softmax_cross_entropy_with_logits`. A softmax over a single logit always returns 1, so the loss is always 0, and nothing trains. (PyTorch's `cross_entropy` with one class returns exactly 0.0.) One probability needs the sigmoid version: `tf.nn.sigmoid_cross_entropy_with_logits`, or `binary_cross_entropy_with_logits` in PyTorch. A logit of 2 with y = 0 then gives a loss of 2.127. Lecture 2 repeats the same call for sentiment (lesson 6).
2. **The loss-surface plot** puts J on an axis that runs below 0. Neither loss can be negative: each term of the cross-entropy is −log of a probability, and MSE is a mean of squares. The plot is a sketch.

## What to keep

- One neuron is a weighted sum plus a bias, then a nonlinearity. The boundary z = 0 is a straight line or plane.
- Nonlinear activations are what let depth draw curved boundaries.
- Use binary cross-entropy with a sigmoid for one probability, and softmax cross-entropy only for two or more classes.
