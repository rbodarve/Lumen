---
id: w44-02-recurrent-neural-networks
title: Recurrent neural networks, unrolled
week: 44
order: 2
minutes: 30
objectives:
  - explain why sequences of different lengths need a model other than a dense network
  - write the simple RNN update and run it over a sequence by unrolling
  - explain weight sharing across time steps and count a SimpleRNN layer's parameters
  - correct four claims in the RNN decks
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Recurrent Neural Networks (new).pdf (sequential data: order, sequential relationship, variable length; examples; two companies' prices with 9 and 5 days; fixed-input networks; feedback loop; unrolling; yesterday and today predict tomorrow; shared weights and biases)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Recurrent Neural Networks.pdf and Recurrent Neural Networks (old).pdf (same text: 'I saw a beautiful ___', near and far dependencies, meaning of recurrent, memory elements called states, temporal dependencies, RNN vs feed-forward table, folded and unfolded model, stacking)"}
verified: false
---
# Recurrent neural networks, unrolled

The "new" RNN deck starts from stock prices. To predict one company's price on day 10, you may have 9 earlier days; for a younger company, only 5. A dense network takes a fixed number of inputs, so it cannot use 9 values for one company and 5 for the other. The two older decks have the same text and start from language: in "I saw a beautiful ___", the best word depends on whether you were at the docks, in a garden or at a bakery.

## The feedback loop

An RNN keeps a **hidden state** h, the decks' "memory element". At each step it combines the new input with the previous state:

```text
h(t) = tanh(W_x · x(t) + W_h · h(t−1) + b)
```

The new deck draws a ReLU in place of tanh; both are used, and tanh is the usual default (Keras `SimpleRNN` uses it). An output layer can read h at any step: at every step for tagging each word, or at the last step only for sentiment or a next-value prediction.

## Unrolling

To compute or train an RNN, draw one copy of the cell per time step and connect each copy's state to the next:

```text
          x(1)        x(2)        x(3)
           │           │           │
h(0) ──▶ [cell] ──▶ [cell] ──▶ [cell] ──▶ h(3) ──▶ output
          W_x,W_h,b   same        same
```

Every copy uses the **same** W_x, W_h and b. That is the new deck's key point: unrolling for 3 days or 50 days never adds weights. It is weight sharing again, this time across time steps rather than image positions. Because the weights do not depend on the length, one network handles 9 days and 5 days alike.

A `SimpleRNN` layer with u units on d inputs therefore has u × d + u × u + u parameters, whatever the sequence length. `SimpleRNN(20)` on 64-dimensional embeddings has 20 × 64 + 20 × 20 + 20 = 1,700, a quarter of the 6,800 of `LSTM(20)` in week 43. The LSTM has four such blocks.

## Four corrections

1. **"Uses input and the previous output."** The decks' table says this. An Elman RNN, the standard form, feeds back its hidden state, not its output. The two are the same only when the output is h itself.
2. **"Just as feed-forward networks, inputs and outputs can be many-to-many, many-to-one and one-to-many."** These patterns describe sequences, and they are what RNNs add. A feed-forward network maps one fixed-size input to one fixed-size output.
3. **The CNN "made a prediction using an image that has a fixed size, no bigger, no smaller."** That is true of the lecture's network, but not of CNNs in general. The convolution and pooling layers accept any size. Only the `Flatten` + `Dense` part fixes the size; global pooling removes that limit.
4. **A copying slip.** The adobo example ends with "you cannot put the engine on a car before you've built the body", copied from the car example above it.

The new deck also says RNNs are "not used very often". Plain RNNs are rare, but their gated forms, LSTM and GRU, are still in use. Transformers have replaced them in most language tasks.

## Summary

- A dense network takes a fixed number of inputs; an RNN reads one step at a time.
- h(t) = tanh(W_x·x(t) + W_h·h(t−1) + b): the hidden state carries the past.
- Unrolling draws one cell per step, all with the same weights.
- SimpleRNN parameters: u·d + u·u + u, independent of the sequence length.
