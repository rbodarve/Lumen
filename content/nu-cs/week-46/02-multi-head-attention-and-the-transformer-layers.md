---
id: w46-02-multi-head-attention-and-the-transformer-layers
title: Multi-head attention and the Transformer layers
week: 46
order: 2
minutes: 35
objectives:
  - compute the sinusoidal positional encoding and explain why the Transformer needs one
  - split a d_model vector into heads and merge them back, and explain why the cost stays the same
  - trace the encoder layer and the decoder layer, with their residual connections and layer normalization
  - count the parameters of one encoder layer and one decoder layer
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/transformer-from-scratch.ipynb (Positional encoding: PE(pos, 2i) = sin(pos/10000^(2i/d_model)), cos for 2i+1, get_angles, positional_encoding(50, 512); Multi-head attention: wq, wk, wv, split_heads, transpose, reshape, final dense, MultiHeadAttention(512, 8) on (1, 60, 512); point_wise_feed_forward_network; EncoderLayer and DecoderLayer with LayerNorm(x + Sublayer(x)), epsilon 1e-6, dropout 0.1; Encoder and Decoder with embedding × sqrt(d_model); Transformer final Dense; hyperparameters num_layers 4, d_model 128, dff 512, num_heads 8; base model 6/512/2048; pe_input=input_vocab_size)"}
verified: false
---
# Multi-head attention and the Transformer layers

Lesson 1 built the attention function. This lesson builds the layers around it, in the notebook's order: positional encoding, multi-head attention, the feed-forward network, then the encoder and decoder layers.

## Positional encoding

Attention treats its input as a set. Shuffle the input words and each output row is shuffled the same way, with nothing else changed. The notebook warns that without position information the model "will effectively see a bag of words". The fix is to **add** a position vector to each word embedding:

PE(pos, 2i) = sin(pos / 10000^(2i/d_model)), PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))

Each pair of dimensions is a sine and cosine wave of one frequency. Dimension 0 completes a cycle every 2π ≈ 6.3 positions. The last pair (i = 255 for d_model = 512) has a wavelength of about 60,600 positions. Position 0 gets (0, 1, 0, 1, …). The code's `2 * (i // 2)` maps dimensions 2i and 2i + 1 to the same frequency. The wave for one frequency at pos + k is a fixed rotation of the wave at pos, so the paper argued that relative positions are easy to learn.

Before adding, the encoder and decoder multiply the embeddings by √d_model (√128 ≈ 11.3 here). The paper gives no reason for this. A common reading is that it keeps the embeddings from being drowned out by the position values, which lie in [−1, 1].

## Multi-head attention

```text
x ─▶ wq, wk, wv (Dense d_model each) ─▶ split into h heads of depth d_model/h
                                             │
                   scaled dot-product attention in every head, in parallel
                                             │
                 concatenate heads ─▶ Dense(d_model) ─▶ output, same shape as x
```

`split_heads` reshapes (batch, seq, d_model) to (batch, seq, h, depth) and transposes to (batch, h, seq, depth). The attention function then runs once over the head axis by broadcasting. After it, a transpose and a reshape put the heads side by side again, and a final `Dense` mixes them.

Each head can learn a different pattern, for example one head for the previous word and another for the verb. Because each head works on d_model/h dimensions, eight heads of depth 16 cost about as much as one head of depth 128. The parameters of the four Dense layers do not depend on h: 4 × (d² + d) = 66,048 for d = 128, the same as PyTorch's `nn.MultiheadAttention(128, 8)` (checked).

## The two layers

The **feed-forward network** is `Dense(dff, relu)` then `Dense(d_model)`. It is applied to each position separately with the same weights, hence "point-wise".

```text
Encoder layer                          Decoder layer
x ─▶ self-attention (padding mask)     y ─▶ masked self-attention (combined mask)
  ─▶ add x, LayerNorm                    ─▶ add y, LayerNorm
  ─▶ feed-forward                        ─▶ attention: Q from decoder, K and V from encoder output
  ─▶ add, LayerNorm                      ─▶ add, LayerNorm
                                         ─▶ feed-forward ─▶ add, LayerNorm
```

Every sublayer is wrapped as LayerNorm(x + Dropout(Sublayer(x))). The **residual connection** x + … gives the gradient a direct path through a deep stack, as in week 44's lesson on vanishing gradients. **Layer normalization** rescales each position's d_model numbers to mean 0 and variance 1, then applies a learned scale and shift. Unlike batch normalization, it does not depend on the other examples in the batch. The notebook puts LayerNorm after the addition, as the 2017 paper did ("post-LN"). Most later models put it before the sublayer ("pre-LN"), which trains more stably in deep stacks without a careful warm-up.

The decoder's middle sublayer is the encoder-decoder attention of weeks 44 and 45. The query comes from the decoder, the keys and values from the encoder output. Its padding mask is built from the source sentence.

## Size

| Part | Parameters (d = 128, dff = 512) |
|---|---|
| Multi-head attention | 4 × (128² + 128) = 66,048 |
| Feed-forward | 128 × 512 + 512 + 512 × 128 + 128 = 131,712 |
| LayerNorm | 2 × 128 = 256 each |
| Encoder layer: 1 attention, 1 FFN, 2 norms | 198,272 |
| Decoder layer: 2 attentions, 1 FFN, 3 norms | 264,576 |

Both totals match PyTorch's `nn.TransformerEncoderLayer` and `nn.TransformerDecoderLayer` with the same sizes (checked). The notebook uses 4 layers each, d_model = 128, dff = 512 and 8 heads; the paper's base model used 6 layers, 512 and 2,048. The embeddings and the final Dense add V × 128 each for the vocabularies of about 8,000 subwords, so they hold most of the parameters.

One quirk: the notebook builds the model with `pe_input=input_vocab_size` and `pe_target=target_vocab_size`. These set how many positions the encoding table covers, so it computes about 8,000 position rows for sentences of at most 40 tokens. It works, but it mixes up two unrelated sizes, the number of positions and the number of words.

## Summary

- Attention ignores order; sinusoidal position vectors are added to the scaled embeddings.
- Multi-head attention splits d_model into h heads, attends in each, concatenates and mixes; parameters do not depend on h.
- Each sublayer: LayerNorm(x + Sublayer(x)); the decoder has a masked self-attention, an encoder-decoder attention and a feed-forward network.
- One encoder layer at d = 128, dff = 512 has 198,272 parameters; one decoder layer has 264,576.
