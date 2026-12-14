---
id: w05-01-from-neuron-to-network
title: "From one neuron to a network"
week: 5
order: 1
minutes: 40
objectives:
  - explain what a hidden layer adds to a linear model
  - build a bent curve from a few ReLU neurons by hand
  - read the notation for layers, neurons and examples
  - count the parameters of a network
sources:
  - {id: dlai-slides-dls, scope: "C1_W1.pdf p. 5-15 (housing example, supervised learning, scale); C1_W3.pdf p. 2-5 (network, representation); 1. Standard notations for Deep Learning.pdf"}
verified: false
---
# From one neuron to a network

A linear model gives every input a fixed weight. One more degree always has the same effect. The world is often not like that. A neural
network solves this with many small models: the outputs of some are the inputs of others.

## A curve that one line cannot follow

A shop rents bicycles. Nobody comes in the cold, many come on a warm day, and few come in great heat:

| Temperature (°C) | 0 | 5 | 15 | 25 | 30 | 35 |
|---|---|---|---|---|---|---|
| Rentals | 0 | 0 | 40 | 80 | 50 | 20 |

The best straight line rises all the way. At 25 °C it predicts 41 in place of 80, and at 35 °C it predicts 54 in place of 20. The line is
not badly trained. It has the wrong shape.

## One neuron

A **neuron** does two steps. You know them from logistic regression:

$$z = \mathbf{w} \cdot \mathbf{x} + b \qquad a = g(z)$$

- z is a weighted sum plus a **bias** b.
- g is the **activation function**. It is a fixed curve. The result a is called the **activation** of the neuron.

With the sigmoid as g, one neuron is exactly logistic regression. Inside networks, a simpler function is more common: the **ReLU**,
$g(z) = \max(0, z)$. It replaces a negative number with 0 and keeps a positive one.

A ReLU neuron is a line with one bend. The neuron $\max(0, t - 5)$ is silent up to 5 °C. From there it grows by 1 for each degree.

## Two neurons make the curve

Take two such neurons, and add their outputs with weights:

$$a_1 = \max(0,\ t - 5) \qquad a_2 = \max(0,\ t - 25) \qquad \hat{y} = 4 a_1 - 10 a_2$$

| t | a₁ | a₂ | 4a₁ − 10a₂ |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 15 | 10 | 0 | 40 |
| 25 | 20 | 0 | 80 |
| 30 | 25 | 5 | 50 |
| 35 | 30 | 10 | 20 |

It matches the table. The first neuron starts the rise at 5 °C. The second one starts at 25 °C and turns the rise of 4 into a fall of 6
for each degree.

```python
import numpy as np

t = np.array([0, 5, 15, 25, 30, 35])
a1 = np.maximum(0, t - 5)
a2 = np.maximum(0, t - 25)
print(4 * a1 - 10 * a2)    # [ 0  0 40 80 50 20]
```

**Each neuron adds one bend.** With more neurons, the curve can have more bends, so it can come close to any continuous curve on a limited
range. Here you chose the numbers by hand. In training, gradient descent finds them.

## Layers

```
 input            hidden layer        output
 (layer 0)        (layer 1)           (layer 2)

 temperature ──┐   ┌─> neuron ──┐
 rain ─────────┼───┼─> neuron ──┼───> neuron ──> rentals
 weekday ──────┤   └─> neuron ──┘
 holiday ──────┘
                each neuron sees
                all four inputs
```

- The **input layer** only holds the features. It does not compute.
- A **hidden layer** is between the input and the output. Its values are not in your data: no table says what they should be.
- The **output layer** gives the prediction.

It is tempting to give the hidden neurons names, such as "pleasant weather" or "day off". The course does this with houses: family size,
walkability, school quality. As a picture this helps. But nobody tells the network these names. You supply only inputs and answers, and
the network finds intermediate values that reduce the cost. They often have no simple name.

This is the main difference from week 4. There, **you** invented the features, such as x². Here the hidden layer learns its own features.

## Notation

Three kinds of index appear, so each has its own place:

| Symbol | Meaning |
|---|---|
| $a^{[1]}$ | square brackets: layer 1 |
| $x^{(3)}$ | round brackets: training example 3 |
| $a_2$ | below: neuron 2, or feature 2 |
| $a^{[1](3)}_2$ | neuron 2 of layer 1, for example 3 |
| $m$, $n_x$ | number of examples, number of features |
| $n^{[l]}$, $L$ | number of neurons in layer $l$, number of layers |

The input layer is layer 0, so $a^{[0]} = x$ and $n^{[0]} = n_x$. It is **not counted** in $L$. The network above has 2 layers: one hidden and
one output layer. Logistic regression is a network with 1 layer.

## Count the parameters

In the usual layer, each neuron is connected to all values of the layer before it. This is a **fully connected** (or dense) layer. Each
neuron has one weight per input and one bias:

$$\text{parameters of layer } l = n^{[l]} \cdot n^{[l-1]} + n^{[l]}$$

The network above has 4 inputs, 3 hidden neurons and 1 output: (3 · 4 + 3) + (1 · 3 + 1) = 15 + 4 = **19 parameters**.

## Where networks are strong, and why now

**Structured data** is a table: each column has a meaning, such as size or age. **Unstructured data** is sound, images or text. One pixel
says nothing alone. There, features made by hand are poor, and learned features are a large advantage.

Networks are an old idea. Three things made them strong:

1. **Data.** A simple model stops improving after some amount of data. A large network can use more.
2. **Computing power.** Large networks need many multiplications, and GPUs do these in parallel.
3. **Better methods.** One example is the ReLU in place of the sigmoid (lesson 4).

With little data, this advantage disappears. Then good features matter more than the kind of model. For tables, tree ensembles (week 6)
are often as good as a network and easier to train. So begin with a simple model as a baseline.

The name "neural" comes from a loose comparison with the brain. Do not use it to reason about networks. They are functions with parameters,
trained with the chain rule.

## Summary

- A neuron: weighted sum plus bias, then an activation function. With a sigmoid it is logistic regression.
- A ReLU neuron is a line with one bend. Several of them together make a curve.
- A hidden layer learns its own features. No one labels them.
- [l] is the layer, (i) is the example. The input layer is not counted.
- A dense layer has $n^{[l]} \cdot n^{[l-1]} + n^{[l]}$ parameters.
