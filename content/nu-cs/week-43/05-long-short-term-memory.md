---
id: w43-05-long-short-term-memory
title: Long short-term memory, gate by gate
week: 43
order: 5
minutes: 35
objectives:
  - map the deck's long-term and short-term memory to the cell state c and the hidden state h
  - write the forget, input and output gate equations and compute one LSTM step
  - explain why the additive cell update eases vanishing gradients, and what it does not fix
  - count the parameters of an LSTM layer
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Long Short Term Memory (new).pdf (RNN to LSTM to transformers, forget gate as percentage of long-term memory to remember, potential long-term memory, input gate, new long-term memory 2.96, output stage, new short-term memory 0.99 × 0.99, unrolled LSTM on two companies' prices for days 1 to 5)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Long Short Term Memory.pdf (outline with backpropagation through time and limitations of RNNs, LSTM handles vanishing gradients, three gates, steps 1 to 3)"}
verified: false
---
# Long short-term memory, gate by gate

Both LSTM decks explain the unit in words and pictures. Their equations are images, and the slides on backpropagation through time and RNN limits carry only headings. This lesson writes the unit out in equations and links them to the decks' words.

## Two memories

An LSTM carries two values from step to step:

| Deck's word | Usual name | Symbol |
|---|---|---|
| Long-term memory | cell state | c |
| Short-term memory | hidden state, also the output | h |

At each step it reads the input x and the previous h, and updates c and h in three stages.

```text
             ┌──────────── forget f ───────────┐
c(t−1) ──────×──────────────(+)─────────────────┬──────────▶ c(t)
                             │                  │
                  input i × potential g       tanh
                                                │
h(t−1), x(t) ──▶ gates f, i, o and g        o × │ ─────────▶ h(t)
```

## The equations

Each gate sees the same input, [h(t−1), x(t)], with its own weights W and bias b. σ is the sigmoid, so every gate value lies between 0 and 1: the decks' "percentage".

```text
f = σ(W_f·[h, x] + b_f)        forget gate: share of c to keep
i = σ(W_i·[h, x] + b_i)        input gate: share of the potential memory to add
g = tanh(W_g·[h, x] + b_g)     potential long-term memory, between −1 and 1
c(t) = f·c(t−1) + i·g          new long-term memory
o = σ(W_o·[h, x] + b_o)        output gate
h(t) = o·tanh(c(t))            new short-term memory
```

The decks' numbers follow these lines. The input stage adds i·g = 0.97 to the kept long-term memory, and the result is 2.96, so the kept part was 1.99. The output stage multiplies o = 0.99 by tanh(c) = 0.99, so the new short-term memory is about 0.98. Note that tanh(2.96) ≈ 0.995, which rounds to 0.99.

**Example.** Set every weight and bias to 0, and start from c = 2 and h = 0. Then f = i = o = σ(0) = 0.5 and g = tanh(0) = 0. The new c is 0.5 × 2 + 0.5 × 0 = 1, and h = 0.5 × tanh(1) ≈ 0.381.

## Why the cell state helps gradients

In a plain RNN, h is rebuilt at every step by a matrix multiply and a tanh. Backpropagation through time multiplies one such factor per step, so the gradient can shrink or grow exponentially with the sequence length.

In an LSTM, c(t) = f·c(t−1) + i·g. The gradient from c(t) to c(t−1) is mainly f, with no squashing in between. When the forget gate stays near 1, the gradient passes many steps almost unchanged.

The decks say the LSTM is "designed to handle" vanishing gradients. It eases them; it does not remove them. If f is often small, the gradient still vanishes. Exploding gradients are not fixed at all; gradient clipping handles those.

## Counting parameters

There are four blocks (f, i, g, o). Each has a weight matrix of size units × (units + input size) and a bias of size units:

parameters = 4 × (units × (units + inputs) + units)

The next-word notebook uses `LSTM(20)` on 64-dimensional embeddings: 4 × (20 × 84 + 20) = 6,800. `Bidirectional` runs a second LSTM over the reversed sequence, so it has 13,600, and it outputs 40 values.

## Summary

- Cell state c is the long-term memory; hidden state h is the short-term memory and the output.
- Gates are sigmoids between 0 and 1; the potential memory g is a tanh between −1 and 1.
- c(t) = f·c(t−1) + i·g, and h(t) = o·tanh(c(t)).
- The additive cell path eases vanishing gradients; clipping is still needed for exploding ones.
- An LSTM layer has 4 × (units × (units + inputs) + units) parameters.
