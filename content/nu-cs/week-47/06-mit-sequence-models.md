---
id: w47-06-mit-sequence-models
title: "MIT lecture 2: from RNNs to self-attention, checked"
week: 47
order: 6
minutes: 35
objectives:
  - fix the lecture's "RNN from scratch" code and count its parameters
  - explain exploding and vanishing gradients as repeated factors of W_hh, and clip a gradient by its norm
  - list the lecture's three fixes for vanishing gradients and say which one LSTMs use
  - correct the claim that scaled dot-product attention is cosine similarity
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L2.pdf (pp.1-10 sequence modeling, one-to-one, many-to-one, one-to-many, many-to-many; pp.11-27 recurrence ŷ_t = f(x_t, h_{t−1}), RNN intuition pseudocode, h_t = tanh(W_hhᵀ h_{t−1} + W_xhᵀ x_t), ŷ_t = W_hyᵀ h_t, unrolled graph with losses L0…L3, RNN from scratch code, SimpleRNN; pp.28-40 design criteria, embeddings, long-term dependencies, order; pp.41-53 backpropagation through time, standard RNN gradient flow, many factors of W_hh, exploding gradients and gradient clipping, vanishing gradients, long-term dependencies; pp.54-58 trick 1 activation functions, trick 2 identity initialization, trick 3 gated cells, LSTM forget/store/update/output; pp.59-68 music generation, sentiment classification with softmax_cross_entropy_with_logits, limitations of RNNs, 'Can we eliminate the need for recurrence?'; pp.69-84 attention as search, query/key/value, Q·Kᵀ/scaling 'also known as the cosine similarity', softmax attention weighting, self-attention head, multiple heads, applications, summary)"}
verified: false
---
# MIT lecture 2: from RNNs to self-attention, checked

Lecture 2 (Ava Amini, 8 January 2024) covers weeks 43–46 in one sitting: recurrence, backpropagation through time, LSTMs and self-attention. This lesson uses it as a review and corrects four slides.

## Recurrence, and a code slide to fix

An RNN keeps a hidden state h_t and updates it with the same weights at every step:

h_t = tanh(W_hhᵀ h_{t−1} + W_xhᵀ x_t),  ŷ_t = W_hyᵀ h_t

One slide calls h_t the "cell state". In week 43 that name belongs to the LSTM's second memory vector, c_t. Here h_t is the hidden state.

The "RNN from scratch" slide builds this as a Keras layer, but its update line is wrong:

```python
self.h = tf.math.tanh(self.W_hh * self.h + self.W_xh * x)   # slide
output = self.W_hy * self.h
```

In TensorFlow, as in numpy and PyTorch, `*` multiplies element by element. The update needs matrix products. The slide's shapes also do not match its equation. It stores W_xh as [rnn_units, input_dim] and h as a column [rnn_units, 1], so the correct line has no transposes:

```python
self.h = tf.math.tanh(self.W_hh @ self.h + self.W_xh @ x)    # x is a column [input_dim, 1]
output = self.W_hy @ self.h
```

The slide's layer has no biases, so with input_dim = 10, rnn_units = 8 and output_dim = 5 it has 8·10 + 8·8 + 5·8 = 184 parameters. PyTorch's `nn.RNN(10, 8)` has 160 parameters, which is 8·10 + 8·8 plus two bias vectors of 8, and no output layer. `tf.keras.layers.SimpleRNN` is the built-in layer (week 44, lesson 2).

## Backpropagation through time

Unrolled, the RNN is a deep network with shared weights. The total loss is the sum of the per-step losses, L = Σ L_t. Its gradient flows back from each L_t through every earlier step (week 44, lesson 2). The gradient that reaches h_0 from step t passes through t factors of the form ∂h_k/∂h_{k−1} = diag(tanh′)·W_hhᵀ.

Picture a scalar version. If each factor is 0.9, fifty steps scale the gradient by 0.9⁵⁰ ≈ 0.005. If each factor is 1.1, fifty steps scale it by 1.1⁵⁰ ≈ 117 (week 44, lesson 3).

- **Exploding gradients** (factors > 1): clip the gradient. Clipping by norm rescales g to g · max_norm/|g| when |g| > max_norm. It keeps the direction. For g = (3, 4) and max_norm 1, the result is (0.6, 0.8). PyTorch calls this `clip_grad_norm_`.
- **Vanishing gradients** (factors < 1): the signal from distant steps fades, so the model learns mostly short-range patterns. The slide puts this as "bias parameters to capture short-term dependencies". It means the training is biased toward short-term patterns. It does not mean the bias terms b. In the example, "the clouds are in the ___" needs two steps back. "I grew up in France, … I speak fluent ___" needs many.

The lecture gives three fixes for vanishing gradients:

1. **Activation:** ReLU's derivative is 1 for z > 0. The derivatives of tanh and sigmoid are at most 1 and 0.25.
2. **Initialization:** start W_hh at the identity matrix and the biases at 0. The slide says this keeps "the weights" from shrinking. More precisely, it keeps the repeated *gradient* factor near 1 at the start of training.
3. **Gated cells:** the LSTM's forget, store, update and output steps (week 43, lesson 5). The cell state is updated by addition, c_t = f_t ⊙ c_{t−1} + i_t ⊙ c̃_t. So the gradient along c passes through f_t, not through W_hh. The slide calls this "partially uninterrupted gradient flow".

## The limits that led to attention

The lecture lists three limits of RNNs: an **encoding bottleneck** (one fixed-size state), **no parallelization** (step t waits for step t − 1), and **short memory**. Week 46, lesson 6 compares these with the Transformer. Feeding a whole sequence into one dense layer removes recurrence, but it fixes the length, loses order and does not scale. Self-attention keeps the parallelism and lets every position look at every other.

A side note on the sentiment slide: it uses `softmax_cross_entropy_with_logits` for a "probability of positive sentiment". This is fine with two output logits (positive, negative). With one logit, it has the problem from lesson 4: the loss is always 0.

## Self-attention as search

The lecture explains attention with a video search. The query is the text you type. The keys are the video titles. The values are the videos themselves. The steps for a sequence are:

1. Add position information to each embedding, because the whole sequence arrives at once.
2. Compute Q, K and V with three linear layers.
3. Score every query against every key and normalize: softmax(Q·Kᵀ / scaling).
4. Multiply the weights by V.

This is week 46, lesson 1's scaled dot-product attention, with scaling = √d_k. One label is wrong: the slide calls Q·Kᵀ/scaling "also known as the cosine similarity". **Cosine similarity** divides by both vector lengths: q·k / (|q||k|). It always lies in [−1, 1] and ignores length. The scaled dot product divides by the constant √d_k, so longer vectors give larger scores. For q = (1, 0) and k = (3, 0), the cosine is 1, but the scaled dot product (d_k = 2) is 3/√2 ≈ 2.12.

The final slides say that each head attends to a different part of the input. In week 46, lesson 2, heads are separate learned projections that run in parallel. They often specialize, but nothing forces them to. The applications slide lists BERT, GPT, AlphaFold2 and the Vision Transformer.

## What to keep

- RNN updates need matrix products (`@`), not `*`, and the shapes must match the equation.
- BPTT multiplies one Jacobian per step. Clip exploding gradients by norm. Use gates, ReLU or identity initialization against vanishing ones.
- Scaled dot-product attention is not cosine similarity: it divides by √d_k, not by the vector lengths.
