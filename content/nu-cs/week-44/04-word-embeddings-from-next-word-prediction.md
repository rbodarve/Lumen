---
id: w44-04-word-embeddings-from-next-word-prediction
title: Word embeddings from next-word prediction
week: 44
order: 4
minutes: 30
objectives:
  - explain why random word numbers are a poor input and what an embedding adds
  - show that an embedding layer is a one-hot input times a weight matrix
  - train a tiny next-word model and explain why words in the same contexts end up close
  - correct the deck's claim about context-dependent numbers
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Word Embeddings (new).pdf (random numbers for words, Brownie and Snowy, more than one number per word, positive and sarcastic 'cute', network with one input per word and identity activations, softmax and cross-entropy, next-word prediction, weights as word embeddings, 2-D plots before and after training)"}
verified: false
---
# Word embeddings from next-word prediction

The new embeddings deck starts with two phrases: "Brownie is cute" and "Snowy is cute". Brownie and Snowy are both pets. If each word gets a random number, say Brownie = 5 and Snowy = −5, the network has no hint that the two words are used alike. The deck's goal: similar words should get similar numbers, and a network should find those numbers itself.

## The network

```text
one-hot word (4 inputs) ──W (4×2)──▶ 2 identity units ──V (2×4)──▶ softmax over 4 words ──▶ next word
```

1. Each unique word gets one input. The current word's input is 1, all others are 0: a **one-hot** vector.
2. Each input connects to two units with identity activations. The deck says these units "do not do anything except give a place to do addition".
3. The units connect to one output per word, then a softmax. Cross-entropy compares the result with the true next word.

The training pairs are (Brownie → is), (is → cute) and (Snowy → is).

## The embedding is a lookup

A one-hot vector times a matrix picks out one row: if word k is 1, then one-hot · W = W[k]. So the two weights leaving each word's input **are** that word's numbers: its embedding. A Keras `Embedding` layer stores exactly this matrix and looks up the row directly, which skips multiplying by all the zeros.

## Why Brownie and Snowy move together

Brownie and Snowy have the same training target: both must predict "is". Their rows of W are used only for that. Backpropagation pushes both rows toward whatever vector makes the output layer predict "is". A small run of this network shows the effect. It uses exercise 2's setup: no biases, starting weights with standard deviation 0.5, 2,000 steps at learning rate 0.5, and five random starts. The cosine similarity of Brownie and Snowy started between −1.00 and 0.88, and ended between 0.98 and 1.00 every time.

The starting scale matters. With standard deviation 1 and learning rate 0.1, the same five starts end between 0.85 and 1.00 after 5,000 steps, and only 0.87 to 1.00 after 50,000. The two rows get almost the same gradient, so they grow in the same direction, but part of their random starting difference stays. Small starting weights leave less of that difference.

This is the **distributional hypothesis**: words that appear in similar contexts get similar vectors. Word2vec (2013) uses the same idea, with a cheaper training objective, on billions of words.

## Two corrections

**"Assign each word more than one number" so the network can follow different contexts.** The deck shows "cute" as positive in "Brownie is cute" and sarcastic in "That's cute", and gives it different numbers, [2, 1] and [2, 2]. An embedding layer cannot do this. It stores one fixed vector per word and returns the same vector in every sentence. Each word gets several numbers because a vector has room for several properties, not because each use gets its own vector. Vectors that change with the sentence are **contextual embeddings**, which models such as transformers compute from the whole sentence.

**"great" in place of "cute".** Several slides say the network predicts "great" after "is", and keeps track of "the positive ways that great is used". The training phrases contain "cute", not "great". The slides were adapted from an example with a different sentence.

## Summary

- Random word numbers carry no similarity; learned embeddings can.
- An embedding layer is one-hot input times a weight matrix: a row lookup.
- Words that predict the same next words get similar rows.
- A plain embedding gives one vector per word in every context; contextual embeddings need the whole sentence.
