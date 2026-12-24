---
id: w44-05-the-embedding-layer-and-tuning
title: The Embedding layer, similarity and tuning
week: 44
order: 5
minutes: 25
objectives:
  - set up a Keras Embedding layer with current arguments
  - measure word similarity with cosine similarity and find nearest neighbours
  - explain why the padding side cannot change an unmasked average but can change Flatten
  - weigh the deck's tuning list against what each change costs
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Word Embeddings.pdf (embeddings as clusters of vectors, TensorFlow projector, Embedding(vocab_size, embedding_dim, input_length), Flatten vs GlobalAveragePooling1D, single sigmoid output, data-based and model-based tuning lists)"}
verified: false
---
# The Embedding layer, similarity and tuning

The older embeddings deck is the Keras side of the previous lesson. It names the layer, shows how to view the learned vectors, and lists ways to tune a sentiment model like week 43's.

## The layer

The deck gives three arguments: `Embedding(vocab_size, embedding_dim, input_length)`. Keras 3.13, installed here, still accepts `input_length` but warns: "Argument `input_length` is deprecated. Just remove it." Write `Embedding(vocab_size, embedding_dim)`, and add `mask_zero=True` when later layers should skip padding. The layer holds vocab_size × embedding_dim weights.

The deck calls embeddings "clusters of vectors". An embedding is one vector per word. Clusters may appear among those vectors after training, for example positive words in one region and negative words in another. They are a result, not the definition.

## Measuring similarity

Similar words should point in similar directions. The usual measure is **cosine similarity**:

```text
cos(a, b) = a · b / (‖a‖ ‖b‖)      between −1 and 1
```

It ignores length. That matters, because frequent words often get longer vectors without being more similar to anything. The TensorFlow projector the deck links to lets you search a word and list its nearest neighbours by cosine distance, 1 − cos. Week 43's notebooks write the files it needs: one row of numbers per word in `vecs.tsv`, and the word itself in `meta.tsv`.

## Flatten or GlobalAveragePooling1D

The deck says `GlobalAveragePooling1D` costs "a little additional computation" and sometimes gives better results. The computation is negligible. The real difference is in parameters: in week 43, the next Dense(6) layer had 9,606 weights after Flatten and 102 after averaging. With so few weights, the averaged model overfits less, which is the likely reason for the better results.

## The tuning list, checked

| Deck's suggestion | What to know |
|---|---|
| More data | Usually the strongest lever. |
| Vocabulary size | Must fit the corpus: rare words seen once or twice get embeddings that are mostly noise. |
| Sequence length | Too short cuts real words; too long adds padding. Check the length distribution, for example its 95th percentile. |
| Pre or post padding | "Usually less of an effect": with an unmasked average it has **no** effect, because a mean ignores order. With Flatten or an LSTM it does matter. |
| Embedding dimensions | More dimensions add vocab_size weights each. |
| Flatten vs average, Dropout, Dense size | Model capacity: compare on validation data, not training accuracy. |

## Summary

- `Embedding(vocab_size, dim)`; drop `input_length`; use `mask_zero=True` to skip padding.
- Cosine similarity compares directions and ignores vector length.
- Averaging wins mainly by having far fewer parameters after it.
- The padding side cannot change an unmasked average.
