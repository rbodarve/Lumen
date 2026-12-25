---
id: w46-06-the-road-to-transformers
title: The road to Transformers
week: 46
order: 6
minutes: 30
objectives:
  - compare the RNN encoder-decoder, the attention encoder-decoder and the Transformer on where source information lives and what runs in parallel
  - compare the per-layer cost of self-attention (n²·d) and recurrence (n·d²), and find the crossover
  - estimate the memory of the attention weights and the longest sequence that fits a budget
  - place BERT, GPT and the original Transformer in the encoder-only, decoder-only and encoder-decoder families
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Sequence to Sequence and Attention.pdf (p.3 Road to Transformers: sequence to sequence, attention, transformers)"}
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Sequence to Sequence Modeling.pdf (Seq2Seq → Attention → Transformers slide; Transformers as the basis of large language models such as GPT)"}
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/transformer-from-scratch.ipynb (introduction: no assumptions about temporal relationships, parallel layer outputs, distant items without many RNN steps, long-range dependencies; downsides: output from the entire history, positional encoding needed; link to arXiv 1706.03762; BERT suggestion in the summary)"}
verified: false
---
# The road to Transformers

Both week 46 decks open with the same route: sequence to sequence, then attention, then Transformers. Weeks 44 to 46 walked it. This lesson puts the three stops side by side and adds the cost that comes with the last one.

## Three stops

| | RNN encoder-decoder (week 45, nb 1) | + attention (week 45, nb 2) | Transformer (week 46) |
|---|---|---|---|
| Source information for the decoder | one context vector | every encoder state | every encoder state, in every layer |
| Steps from source word 1 to the decoder | about n (through the RNN) | 1 (attention) | 1 |
| Training: positions in parallel? | no, step by step | no, step by step | yes, the whole sequence at once |
| Word order comes from | recurrence | recurrence | positional encoding |
| Generation | one token at a time | one token at a time | one token at a time |

The notebook's list of advantages matches the table: layer outputs computed in parallel, and distant words affecting each other "without passing through many RNN-steps". Its downside about using "the entire history" is the n² cost below. Generation stays sequential in all three, because each new token depends on the previous one.

## Cost per layer

For a sequence of n positions with d numbers each:

- **Self-attention** compares every pair of positions: about n² · d operations, plus n² weights per head.
- **Recurrence** multiplies a d × d matrix at each of n steps: about n · d² operations, but they must run one after another.

Self-attention is cheaper when n < d. With n = 40 tokens and d = 128 (lesson 2's model), self-attention needs 204,800 multiply-adds and recurrence 655,360. With n = 1,000 and d = 512, self-attention needs 512 million and recurrence 262 million. Vaswani et al. (2017) list these costs in their Table 1. They argued that sentence lengths in translation are mostly below d, and that the parallelism matters more than the count.

## Memory of the attention weights

Training must keep each layer's attention weights for the backward pass: batch × heads × layers × n² numbers. For n = 512, 8 heads, 6 layers, batch 32 and 4-byte floats, that is 1.5 GiB for the weights alone, before activations and the model itself. Doubling n multiplies this by 4. On a 4 GB GPU, sequence length is often the first limit. PyTorch's `F.scaled_dot_product_attention` can pick memory-efficient kernels that do not store the full n × n matrix, so the real figure can be lower.

## Three families

The original Transformer is an **encoder-decoder**, as in lesson 2: translation, summarisation, any input-to-output task. Later models keep one half:

- **Encoder-only** (BERT, week 45 lesson 6): self-attention without a look-ahead mask, so every token sees the whole text. Good for classification and tagging; not for generating text.
- **Decoder-only** (GPT): masked self-attention only, with no encoder and no cross-attention. It is trained to predict the next token. A prompt plays the role of the source sentence.

The notebook's closing suggestion, to build BERT from its layers, works because an encoder layer is all BERT needs.

## Summary

- From one context vector, to every encoder state, to every state in every layer; only the Transformer trains all positions in parallel.
- Self-attention costs about n²·d per layer, recurrence n·d²; self-attention is cheaper when n < d.
- Attention weights take batch × heads × layers × n² numbers; doubling n quadruples them.
- Encoder-only (BERT), decoder-only (GPT) and encoder-decoder (the original Transformer).
