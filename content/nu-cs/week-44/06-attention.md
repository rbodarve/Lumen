---
id: w44-06-attention
title: Attention, step by step
week: 44
order: 6
minutes: 30
objectives:
  - explain the fixed-size context vector bottleneck of a basic encoder-decoder
  - compute similarity scores, attention weights and a context vector for one decoder step
  - distinguish Bahdanau's additive score from the dot-product score and its scaled form
  - correct the deck's link between vocabulary size and sentence length
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Attention.pdf (limits of encoder-decoder: one context vector, 'Time heals all old wounds', LSTMs still forget early words, a path from every input to the decoder, Bahdanau et al. soft attention arXiv 1409.0473, similarity scores, attention as a step towards transformers, Lena Voita's seq2seq and attention notes)"}
verified: false
---
# Attention, step by step

A basic encoder-decoder, used for translation, reads the whole input with an LSTM. It then hands the decoder one vector, the final state. The deck calls this the main limit: the whole sentence must fit into a single fixed-size **context vector**. In "Time heals all old wounds", losing the first word "Time" changes the meaning, and even an LSTM's long-term path has to carry everything at once.

**Attention** adds a direct path from every encoder step to every decoder step. Bahdanau, Cho and Bengio introduced it in 2014 (arXiv 1409.0473) for translation.

## One decoder step

The encoder keeps its state at every input position: h(1), …, h(T). At each output step, the decoder has its own state s.

```text
h(1) h(2) … h(T)      encoder states
  │    │      │
  └── score(s, h(j)) ──▶ e(j) ──softmax──▶ α(j) ──▶ context c = Σ α(j)·h(j) ──▶ decoder predicts the next word
```

1. **Score** each encoder state against s: a similarity score e(j).
2. **Softmax** the scores into weights α(j) that are positive and add up to 1.
3. **Context**: the weighted sum c = Σ α(j)·h(j).
4. The decoder combines c with s to predict the next output word.

The weights are recomputed at every output step, so each output word can look at different input words.

**Example.** Take encoder states (1, 0), (0, 1), (1, 1) and decoder state s = (2, 0), with the dot product as score. The scores are 2, 0 and 2. The softmax gives weights 0.468, 0.063 and 0.468. The context is 0.468·(1, 0) + 0.063·(0, 1) + 0.468·(1, 1) = (0.937, 0.532). The second state is almost ignored, because it points away from s.

## Which score?

| Score | Formula | Source |
|---|---|---|
| Additive | vᵀ tanh(W₁·s + W₂·h) | Bahdanau et al., 2014: the deck's "original paper" |
| Dot product | s · h | Luong et al., 2015 |
| Scaled dot product | s · h / √d | Transformers (Vaswani et al., 2017) |

The deck credits Bahdanau but never names its score formula. Its figures multiply and add, so its scores are dot products, Luong's score. The first decoder step has state (0.91, 0.38) and encoder outputs (−0.76, 0.75) and (0.01, −0.01). The scores are −0.76·0.91 + 0.75·0.38 = −0.41 and 0.005 ≈ 0.01, and the softmax gives the deck's 0.4 and 0.6. (At the next step, the second score is −0.017, which the deck writes as −0.01.) The dot product is the simplest score and the one transformers use. Bahdanau's paper used a small network, the additive score. Transformers divide by √d, where d is the vector length: without it, long vectors give large scores, and the softmax puts almost all weight on one position.

## A correction and a cost

The deck says that with a vocabulary of thousands of words "we could input longer and more complicated sentences". Vocabulary size and sentence length are separate. A large vocabulary means more possible words, not longer inputs. The bottleneck is the sentence length: a longer sentence must squeeze more words into the same vector.

Attention has a cost. Each output step scores every input step, so a translation computes T_in × T_out scores. For the sentence lengths in translation this is cheap. Transformers apply attention among all positions of long texts, so this cost grows with the square of the length.

## Summary

- A basic encoder-decoder squeezes the input into one fixed-size vector.
- Attention: score every encoder state, softmax the scores, take the weighted sum.
- Bahdanau used an additive score; transformers use the scaled dot product.
- The bottleneck grows with sentence length, not with vocabulary size.
