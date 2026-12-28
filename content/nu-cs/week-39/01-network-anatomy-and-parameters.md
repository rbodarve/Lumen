---
id: w39-01-network-anatomy-and-parameters
title: "Network anatomy: layers, weights, biases and parameter counts"
week: 39
order: 1
minutes: 30
objectives:
  - describe input, hidden and output layers and what decides their sizes
  - state what a bias does, and correct the deck's account of it
  - count the parameters of a fully connected network from its layer sizes
  - write a layer's forward pass as one matrix product
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Introduction to Neural Networks.pdf (layers, weights, biases, parameter counts, GPT sizes, how a network makes a prediction)"}
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Neural Networks.pdf (neural function, logistic unit, feed-forward process, weight matrix dimensions, vectorization)"}
verified: false
---
# Network anatomy: layers, weights, biases and parameter counts

Two decks introduce neural networks this week. The first is a gentle tour with a cat-versus-dog example. The second, adapted from well-known university slides, gives the matrix notation. This lesson combines them into one picture, then counts what a network actually learns.

## Layers

A feed-forward network has three kinds of layer:

- The **input layer** holds the features. Its size is fixed by the data: one unit per feature (784 for a flattened 28×28 image). It does no computation.
- **Hidden layers** compute intermediate features. Their number and sizes are design choices, as the first deck says: "one of the first things you decide".
- The **output layer** has one unit per output the task needs: one for regression or binary classification, K for K-class classification. The deck's "number of nodes depends on the number of outcomes" means this.

Each unit computes z = w·x + b and then an activation a = g(z) (week 38). The output of one layer is the input of the next, which is why the network is called **feed-forward**.

## Weights

The deck's example predicts cat or dog from features such as ear length and claw sharpness. It says that because dogs have longer ears, the ear-length weight "has a stronger influence". The idea is right, with one correction: what matters is the weight's size **relative to the scale of the feature**. Measure ear length in millimetres instead of centimetres and the learned weight shrinks by a factor of 10 for the same influence. That is one reason inputs are usually standardised before training.

## Biases

The deck calls biases "additional units that can activate neurons even if an input is zero", "entirely separate from the network but not optional". It explains them with "dogs do not purr, so adding a bias prevents neurons from producing a zero output".

That explanation misses the point. A bias is an ordinary learned parameter of each unit, as much part of the network as the weights. Its job is to **shift the threshold**. Without a bias, z = w·x is 0 whenever x = 0, so every unit's decision boundary must pass through the origin. With a bias, z = w·x + b, and the boundary can sit anywhere. A sigmoid unit with b = −30 stays near 0 until the weighted inputs exceed about 30 (lesson 02 uses exactly this to build logic gates).

The second deck shows the standard trick: add a constant input x₀ = 1, so the bias becomes just one more weight θ₀. That is why its weight matrix from layer j to layer j+1 has dimension s_{j+1} × (s_j + 1): one row per unit in the next layer, one column per input plus one for the bias.

## Counting parameters

A fully connected layer from n inputs to m units has n·m weights and m biases: (n + 1)·m parameters. For layer sizes [784, 128, 10], as in this week's Keras notebook:

```text
784·128 + 128 = 100,480
128·10  + 10  =   1,290
total         = 101,770
```

The deck's small diagram has 6 weights and 3 biases, 9 parameters. It then compares GPT models: GPT-1 with 117 million, GPT-2 with 1.5 billion, GPT-3 with 175 billion. Those figures come from published papers. GPT-1's own paper gives no count, though: the 117 million comes from the GPT-2 paper, which lists a model of the original GPT's size. Its "GPT-4: 1 trillion" is a rumour: OpenAI has not published GPT-4's size. When a slide quotes a number, check whether a primary source exists.

## The forward pass as matrices

Stack a layer's weights into a matrix W of shape (m, n), one row per unit, and its biases into a vector b of length m. For a batch X of shape (N, n), one example per row:

```text
Z = X Wᵀ + b        shape (N, m)
A = g(Z)
```

One matrix product computes every unit for every example at once. This is the "vectorization" slide of the second deck, and it is what libraries run on a GPU. PyTorch's `nn.Linear(n, m)` stores exactly such a W of shape (m, n) and b of length m.

## The brain analogy

The second deck opens with neurons, synapses and a 2012 comparison of computers with the brain. The analogy explains the name. It does not explain how artificial networks work: a unit is a weighted sum and a fixed curve, trained by gradient descent, which biological neurons do not do. The second deck says this in passing: artificial networks are "not nearly as complex or intricate as the actual brain structure". The first deck only says the design is "inspired by the human brain". Treat the biology as history, not as a design guide.

## Summary

- Input size comes from the data, output size from the task, hidden sizes are choices.
- A bias shifts a unit's threshold; it is a learned parameter like any weight.
- A dense layer from n to m units has (n + 1)·m parameters.
- A layer's forward pass is Z = X Wᵀ + b, then A = g(Z).
- GPT-4's parameter count has never been published.
