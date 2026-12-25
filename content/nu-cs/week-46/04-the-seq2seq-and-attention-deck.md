---
id: w46-04-the-seq2seq-and-attention-deck
title: The Seq2Seq and Attention deck
week: 46
order: 4
minutes: 30
objectives:
  - state the encoder-decoder pipeline and its training loss, −log p(y_t | y_<t, x)
  - explain the fixed-representation problem and how attention removes it
  - compare the dot-product, bilinear and MLP attention scores, including their parameter counts
  - read an alignment figure and explain why attention learns only "nearly" an alignment
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Sequence to Sequence and Attention.pdf (p.3 Road to Transformers; p.10-15 encoder-decoder framework and pipeline; p.16-19 two RNNs, Sutskever et al. arXiv 1409.3215, similar sentences close; p.20-22 training: p* = onehot(y_t), Loss = −log p(y_t | y_<t, x); p.25-28 fixed encoder representation, 'compress the universe into 512 numbers'; p.29-31 attention; p.41-42 score functions: dot-product h_tᵀ s_k, bilinear h_tᵀ W s_k, MLP w₂ᵀ tanh(W₁[h_t, s_k]); p.43-44 attention learns (nearly) alignment, two English-French maps; p.45 Lena Voita's NLP course)"}
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Sequence to Sequence and Attention (old).pdf (same size and the same text as the current deck; only the file bytes differ)"}
verified: false
---
# The Seq2Seq and Attention deck

The course ships this deck twice, as "Sequence to Sequence and Attention" and an "(old)" copy. Both files have the same size and the same text, so this lesson covers one deck. It follows Lena Voita's NLP course notes, which its last slide cites. Its opening slide sets the route of weeks 44 to 46: sequence to sequence, then attention, then Transformers.

## The encoder-decoder pipeline

A **sequence-to-sequence** task maps one sequence to another of a different length; translation is the main example. The deck's pipeline:

1. Feed the source and the previously generated target words into the network.
2. Get a vector for the context (source plus previous target words) from the decoder.
3. From that vector, predict a probability distribution over the next token.

In training, "previously generated" means the **reference** words, not the model's guesses. This is the teacher forcing of week 45. The simplest model uses two RNNs: the encoder's final state becomes the decoder's first state (Sutskever et al., 2014). One slide shows that paper's finding that sentences with the same meaning but a different structure, such as active and passive voice, get nearby encoder states.

## The training loss

At step t the model outputs a distribution p over the vocabulary. The target is p* = onehot(y_t). The cross-entropy −Σ p*_w log p_w has only one non-zero term, so

Loss = −log p(y_t | y_<t, x)

This is the masked cross-entropy of week 45, summed or averaged over the target positions. One small slip: the slide writes the source as x₁ … x_n and the target as y₁ … y_n. The two lengths are generally different, so the target should end at y_m.

## Why a single vector fails

The deck asks you to imagine the whole universe squeezed into one vector of 512 numbers. The serious version: the encoder must compress any sentence into a fixed size, and the decoder needs **different** parts of the source at different steps. Attention fixes both. The encoder keeps a vector for every source token, and at each decoder step attention decides which of them matter.

## Three scores

The deck writes the decoder state as h_t and an encoder state as s_k. Weeks 44 and 45 used the opposite letters (s for the decoder, h for the encoder); only the names change.

| Score | Formula | Parameters (both states 512) | Known as |
|---|---|---|---|
| Dot product | h_tᵀ s_k | 0 | Luong et al., 2015 |
| Bilinear | h_tᵀ W s_k | 512 × 512 = 262,144 | Luong's "general" score |
| MLP | w₂ᵀ tanh(W₁ [h_t ; s_k]) | 1,024 × 512 + 512 = 524,800 (hidden size 512, no biases) | Bahdanau's additive score |

The dot product needs both states to have the same size, and it learns nothing of its own. The bilinear form lets W relate states of different sizes or meanings. The MLP score is exactly what week 45's `attn_fc` and `v_fc` computed, with a bias added there. None of the three divides by √d; the Transformer's scaled dot product (lesson 1) does.

## Alignment, nearly

The deck shows two attention maps from Bahdanau et al. (2014), English to French. Most bright cells lie on the diagonal: word order is similar. In "European Economic Area" → "zone économique européenne", the bright cells form an anti-diagonal block: French reverses the order, and attention follows it without being told. "Nearly" means two things. The weights are soft: "a été signé" spreads its weight over "was signed". And the model never sees alignment labels; the alignment emerges from the translation loss, as in week 45's attention plot.

## Summary

- Encoder-decoder: encode the source, then predict each target token from the source and the earlier target tokens.
- Training loss per step: −log p(y_t | y_<t, x), the cross-entropy against a one-hot target.
- One fixed vector must hold the whole sentence; attention gives the decoder every encoder state.
- Scores: dot product (0 parameters), bilinear (d × d), MLP (Bahdanau's additive score).
- Attention maps follow word-order changes such as "zone économique européenne", without alignment labels.
