---
id: w46-01-scaled-dot-product-attention-and-masks
title: Scaled dot-product attention and masks
week: 46
order: 1
minutes: 35
objectives:
  - compute scaled dot-product attention with queries, keys and values, and explain the division by √d_k
  - build the padding mask, the look-ahead mask and their combination
  - explain why a mask is added as a large negative number before the softmax
  - map the notebook's mask convention onto PyTorch's two opposite conventions
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/transformer-from-scratch.ipynb (TensorFlow tutorial 'Transformer model for language understanding', 2019; self-attention advantages and downsides; Masking: create_padding_mask 1 at pad value 0, shape (batch, 1, 1, seq_len); create_look_ahead_mask with band_part; Scaled dot product attention: Attention(Q, K, V) = softmax(QKᵀ/√d_k)V, variance d_k argument, mask * -1e9; temp_k, temp_v, temp_q examples; create_masks with tf.maximum)"}
verified: false
---
# Scaled dot-product attention and masks

The notebook is Google's 2019 TensorFlow tutorial that builds the Transformer of Vaswani et al. (2017) and trains it to translate Portuguese to English. Weeks 44 and 45 used attention as an add-on to an RNN. The Transformer drops the RNN: every layer is attention plus a small feed-forward network. This lesson covers its attention function and its masks.

## Queries, keys and values

Week 44's attention scored a decoder state against encoder states, then averaged those states. The Transformer splits the roles into three matrices:

- **Q** (queries): what each position is looking for, one row per position.
- **K** (keys): what each position offers to be matched against.
- **V** (values): what each position hands over when it is matched.

Attention(Q, K, V) = softmax(Q Kᵀ / √d_k) V

Row i of Q Kᵀ holds the dot products of query i with every key. The softmax runs along each row, so each query's weights add up to 1. Each output row is the weighted average of the value rows. In **self-attention**, Q, K and V all come from the same sequence, so every position can look at every other position in one step.

**The notebook's example.** Four keys (10, 0, 0), (0, 10, 0), (0, 0, 10), (0, 0, 10) carry the values (1, 0), (10, 0), (100, 5), (1000, 6); d_k = 3.

| Query | Weights | Output |
|---|---|---|
| (0, 10, 0) | (0, 1, 0, 0) | (10, 0) |
| (0, 0, 10) | (0, 0, 0.5, 0.5) | (550, 5.5) |
| (10, 10, 0) | (0.5, 0.5, 0, 0) | (5.5, 0) |

A query that matches one key returns that key's value. A query that matches two keys equally returns the mean of their values. The notebook's saved outputs show exactly these weights and outputs. The notebook says the softmax over K "decides the amount of importance given to Q". Read it the other way: each query decides how much weight each key receives.

## Why divide by √d_k?

If the entries of q and k are independent with mean 0 and variance 1, then q · k is a sum of d_k such products, so its variance is d_k. A simulation gives variances 4.0, 64.1 and 514 for d_k = 4, 64 and 512. Large scores push the softmax towards a one-hot vector, where its gradient is almost 0. Take 8 random scores with standard deviation 8, as for d_k = 64. In two such draws, the largest softmax weight was 1.000 and 0.957 without scaling, and 0.408 and 0.273 after dividing by 8 = √64. Dividing by √d_k brings the variance back to 1. Week 44's table called this the scaled dot product.

## Masks

A **mask** marks the positions a query must not use. The notebook adds mask × (−10⁹) to the scaled scores before the softmax; exp of a very negative number is 0, so those weights vanish. Multiplying the weights by 0 after the softmax would be wrong: the remaining weights would no longer add up to 1.

1. **Padding mask.** `create_padding_mask` puts a 1 wherever the token id is 0, the padding id. For [7, 6, 0, 0, 1] it gives [0, 0, 1, 1, 0]. Its shape (batch, 1, 1, seq_len) broadcasts over heads and query positions: no query may look at a pad key.
2. **Look-ahead mask.** The decoder must not see the words it is about to predict. `1 − band_part(ones, −1, 0)` keeps the lower triangle as 0 and puts 1 above the diagonal. For length 3:

```text
          key 0  key 1  key 2
query 0     0      1      1      position 0 sees only itself
query 1     0      0      1
query 2     0      0      0      position 2 sees everything before it
```

3. **Combined mask.** For the decoder's self-attention, `create_masks` takes the element-wise maximum of the look-ahead mask and the target's padding mask. A position is blocked if either mask blocks it.

## The convention trap

In the notebook, **1 means blocked**. PyTorch uses two opposite conventions, both checked:

| PyTorch API | Boolean mask means |
|---|---|
| `nn.MultiheadAttention(key_padding_mask=...)` | True = ignore this key (same as the notebook) |
| `F.scaled_dot_product_attention(attn_mask=...)` | True = this position **may** attend (the opposite) |

A mask with the wrong meaning does not raise an error. The model trains, but it attends only to padding or only to the future. When you port code, check one small example by hand.

## Summary

- Attention(Q, K, V) = softmax(Q Kᵀ / √d_k) V: queries score keys, weights average values.
- q · k has variance d_k; dividing by √d_k keeps the softmax away from one-hot.
- Masks add −10⁹ before the softmax: padding mask for pad keys, look-ahead mask for future positions, their maximum in the decoder.
- Check the mask convention of each API: True can mean "blocked" or "allowed".
