---
id: w47-01-the-transformer-deck
title: The Transformer deck
week: 47
order: 1
minutes: 30
objectives:
  - fill in the deck's table of where seq2seq, seq2seq with attention and the Transformer use attention
  - name the three attention blocks of the Transformer and where each gets its queries, keys and values
  - explain the deck's "constant number of steps" claim and its limit
  - list three gaps in the deck and correct them
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Transformers.pdf (p.3 Vaswani et al. 'Attention Is All You Need', de-facto standard; p.4 using only attention; p.5-7 table: processing within encoder, within decoder, decoder-encoder interaction for seq2seq without attention, with attention, Transformer; p.8 architecture figure; p.13-15 'I arrived at the bank after crossing the …', RNNs O(N) steps vs constant steps; p.22 masked decoder self-attention, <bos> I saw a cat; p.23 annotated architecture: encoder self-attention, decoder masked self-attention, decoder-encoder attention, feed-forward, residuals and layer normalization; outline with Similarity Score; p.24 Lena Voita's course)"}
verified: false
---
# The Transformer deck

This deck is the course's summary of the Transformer. Most of its pictures come from Lena Voita's NLP course, which its last slide cites. Week 46 built the same model in code. This lesson reads the deck for its framing and checks its claims.

## One table, three models

The deck builds a table column by column:

| | Seq2seq without attention | Seq2seq with attention | Transformer |
|---|---|---|---|
| Processing within the encoder | RNN/CNN | RNN/CNN | attention |
| Processing within the decoder | RNN/CNN | RNN/CNN | attention |
| Decoder-encoder interaction | static fixed-size vector | attention | attention |

Week 45's two notebooks fill the first two columns, and week 46's notebook fills the third. "Using only attention" is slightly too strong: each layer also has a feed-forward network, and the model needs residual connections, layer normalization and positional encodings (lesson 3).

## Three attention blocks

The deck's final slide labels every block of the architecture:

| Block | Queries from | Keys and values from | Mask |
|---|---|---|---|
| Encoder self-attention | encoder states | encoder states | padding |
| Decoder self-attention | decoder states | decoder states | look-ahead (+ padding) |
| Decoder-encoder attention | decoder states | encoder output | source padding |

**Self-attention** works between representations "of the same nature", such as all encoder states in one layer. The decoder-encoder block is the attention of weeks 44 and 45. Its masked decoder slide shows "<bos> I saw a cat .": a token may look at the tokens before it, and later tokens are crossed out.

## Constant steps, with a limit

The deck asks what "bank" means in "I arrived at the bank after crossing the …". The answer depends on a later word, "street" or "river". The deck says an RNN needs O(N) steps to read a sentence of length N, while a Transformer "sees all words at once" in a constant number of steps.

Both halves are right for **reading** a sentence, as in the encoder or in training. One layer of self-attention connects every pair of words in one step; the number of sequential steps is the number of layers, whatever the length. Two limits:

1. The work per layer still grows as N² (week 46, lesson 6). "Constant steps" means constant **sequential** steps, not constant cost.
2. **Generating** a sentence is still one token at a time (week 46, lesson 3). A decoder writing N words needs N steps, as an RNN does.

## Three gaps in the deck

1. **A promised section is missing.** The outline lists "Similarity Score", but no slide defines one. The scores are week 46's scaled dot product, softmax(QKᵀ/√d_k).
2. **The multi-head slide is blank.** It shows an empty box labelled "heads work independently"; the animation was lost in the PDF. Week 46, lesson 2 has the content: split d_model into h heads, attend in each, concatenate, mix with a final Linear.
3. **Positions as a second embedding.** The deck says there are "two sets of embeddings: for tokens and for positions". That describes **learned** position embeddings. The paper used fixed sinusoids, and reported that learned embeddings gave nearly identical results (lesson 3).

## Summary

- The Transformer replaces RNNs inside the encoder and the decoder with attention; the decoder-encoder link was already attention.
- Three blocks: encoder self-attention, masked decoder self-attention, decoder-encoder attention.
- One self-attention layer connects all word pairs in one step; cost still grows as N², and generation is still token by token.
- The deck's similarity score and multi-head content are in week 46.
