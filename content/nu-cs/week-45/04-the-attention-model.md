---
id: w45-04-the-attention-model
title: The attention model in PyTorch
week: 45
order: 4
minutes: 35
objectives:
  - trace the tensors through the bidirectional GRU encoder, the Attention module and the attention decoder
  - write Bahdanau's additive score as one Linear layer on a concatenation
  - explain why the notebook's attention also looks at padding, and how a mask fixes it
  - count the model's parameters, including PyTorch's two GRU bias vectors
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/2 - Neural Machine Translation by Jointly Learning to Align and Translate.ipynb (same Multi30k data pipeline as notebook 1; Encoder: bidirectional GRU, hidden[-2] and hidden[-1], fc + tanh to the decoder's first state; Attention: attn_fc on cat(hidden repeated, encoder_outputs), tanh, v_fc without bias, softmax over source; Decoder: GRU on cat(embedded, weighted), fc_out on cat(output, weighted, embedded), assert output == hidden; init normal(0, 0.01), biases 0; 20,518,405 parameters)"}
verified: false
---
# The attention model in PyTorch

Notebook 2 keeps the data pipeline of notebook 1: Multi30k, spaCy tokens, the same vocabularies and padded batches. Only the model changes. It follows Bahdanau, Cho and Bengio (2014), whose attention you met in week 44, lesson 6.

```text
German ids ─▶ Embedding ─▶ bidirectional GRU ─▶ encoder_outputs [src len, batch, 1024]
                                   │
                    last forward + last backward state ─▶ Linear + tanh ─▶ s₀ [batch, 512]

each decoder step t:
  s(t-1), encoder_outputs ─▶ Attention ─▶ a [batch, src len] ─▶ weighted = Σ a(j)·h(j) [batch, 1024]
  [embedded(y(t-1)) ; weighted] ─▶ GRU ─▶ s(t)
  [s(t) ; weighted ; embedded] ─▶ fc_out ─▶ scores over V_en
```

## The encoder

The encoder runs one GRU forwards and one backwards over the embedded source (`bidirectional=True`). At each position j it concatenates both states into h(j) of size 2 × 512 = 1024. So h(j) describes word j together with the words on both sides of it.

The decoder needs a first state s₀ of size 512. The encoder takes the last state of the forward GRU, `hidden[-2]`, and the last state of the backward GRU, `hidden[-1]`. It concatenates them and applies `Linear(1024, 512)` and `tanh`. The index −2 and −1 work because PyTorch stacks the final states as [forward₁, backward₁, forward₂, backward₂, …], so the last two rows belong to the top layer.

A GRU, unlike an LSTM, has no cell state. That is why `hidden` is one tensor here, not the (h, c) pair of notebook 1.

## The Attention module

The additive score from week 44 is e(j) = vᵀ tanh(W₁·s + W₂·h(j)). The notebook writes W₁·s + W₂·h(j) as **one** `Linear` on the concatenation [s ; h(j)]: a weight matrix applied to a stacked vector equals the sum of its two blocks applied to each part. The `Linear` also adds a bias.

1. `hidden.unsqueeze(1).repeat(1, src_length, 1)` copies s once per source position.
2. `attn_fc` maps [s ; h(j)] (512 + 1024 inputs) to 512 numbers; `tanh` follows.
3. `v_fc`, a `Linear(512, 1, bias=False)`, gives one score per position. A bias here would add the same number to every score, and the softmax would cancel it.
4. `softmax(dim=1)` turns the scores into weights a(j) over the source positions.

The score uses the **previous** decoder state s(t−1), before the GRU step, as in the paper.

## The decoder

`torch.bmm(a, encoder_outputs)` is a batch of matrix products: [batch, 1, src len] × [batch, src len, 1024] gives the weighted sum, shape [batch, 1, 1024]. The GRU reads [embedding ; weighted] and returns s(t). `fc_out` then reads three things: s(t), the weighted sum and the embedding of the input word. This is the paper's design: the context vector reaches the output layer directly, not only through the GRU.

The decoder GRU has one layer and runs one step, so its `output` and its `hidden` are the same tensor. The notebook checks this with `assert (output == hidden).all()`.

## Padding gets attention too

The source batch is padded to the longest sentence. The softmax runs over **all** positions, so `<pad>` positions also receive weight. Example: real scores (1.0, 2.0, 0.5) and three pad scores of 0.3. The pads take 26% of the weight, and the real weights shrink from (0.23, 0.63, 0.14) to smaller values. The same sentence then gets a different context depending on the other sentences in its batch.

The fix is a **mask**: set the scores of pad positions to a large negative number, such as −10¹⁰, before the softmax. Their weights become 0, and the real weights are exactly those of the unpadded sentence. (These numbers were checked with PyTorch.) Notebook 2 has no mask. `translate_sentence` encodes one sentence without padding, so the leak only affects training and the loss on validation and test data. The bidirectional encoder has a related leak: without `pack_padded_sequence`, the forward GRU also reads the pads, and the backward GRU starts on them.

## Initialisation and size

`init_weights` draws every weight from N(0, 0.01²) and sets every bias to 0. PyTorch's GRU has three gate blocks, each with two bias vectors, so a layer has 3 × (h × (inputs + h) + 2h) parameters. With V_de = 7,853 and V_en = 5,893:

| Part | Parameters |
|---|---|
| Encoder: embedding, GRU both directions, fc | 2,010,368 + 2,365,440 + 524,800 |
| Attention: attn_fc, v_fc | 786,944 + 512 |
| Decoder: embedding, GRU (input 1,280) | 1,508,608 + 2,755,584 |
| Decoder: fc_out (input 1,792) | 10,566,149 |
| Total | 20,518,405 |

This matches the notebook's `count_parameters` output, and was checked with PyTorch. Half the model sits in `fc_out`, because its input grew from 512 to 1,792.

## Summary

- The encoder's h(j) joins a forward and a backward GRU state; s₀ comes from their last states through Linear + tanh.
- One `Linear` on [s ; h(j)] is the additive score's W₁·s + W₂·h(j); `v_fc` needs no bias.
- Without a mask, pad positions take attention weight; set their scores to a large negative number.
- The model has 20.5 million parameters, half of them in `fc_out`.
