---
id: w47-02-queries-keys-values-in-context
title: Queries, keys and values in context
week: 47
order: 2
minutes: 30
objectives:
  - explain the query, key and value roles with the deck's three sentences
  - compute by hand how self-attention moves "bank" towards "river" or "street"
  - explain why the model learns three separate projections instead of using each vector directly
  - explain how one self-attention layer turns a static word embedding into a contextual one
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Transformers.pdf (p.13-15 the bank sentence; p.16 tokens try to understand themselves better in context of each other: look at other tokens, gather context, update token representation, layer k to k + 1; p.17 each vector receives three representations: W_Q query 'Hey there, do you have this information?', W_K key 'Hi, I have this information - give me a large weight!', W_V value 'Here's the information I have!'; p.18 multi-head attention, heads work independently)"}
verified: false
---
# Queries, keys and values in context

Week 44's word embeddings gave each word one vector, whatever its sentence. "Bank" got the same vector next to "river" as next to "street". Self-attention fixes this: each layer updates every token's vector using the other tokens. The deck's phrase is "tokens try to understand themselves better in context of each other".

## Three roles

Each token vector x is multiplied by three learned matrices. The deck gives each role a line of dialogue:

| Role | Computed as | The deck's line | What it does |
|---|---|---|---|
| Query | W_Q x | "Hey there, do you have this information?" | what this token is looking for |
| Key | W_K x | "Hi, I have this information – give me a large weight!" | what this token can be matched on |
| Value | W_V x | "Here's the information I have!" | what this token passes on when matched |

For one token, its query is scored against every key (including its own), the softmax turns the scores into weights, and the weighted sum of the values becomes the token's update. With a residual connection (lesson 3), the new vector is the old one plus this update.

## "Bank", by hand

Take 2-dimensional embeddings: bank = (1, 1), river = (0, 2), street = (2, 0). To keep the arithmetic short, let W_Q, W_K and W_V be the identity, and use the scaled dot product with d = 2.

**"bank river".** Bank's scores: bank · bank / √2 = 2/√2 and bank · river / √2 = 2/√2. They are equal, so the weights are 0.5 and 0.5. Bank's output is 0.5·(1, 1) + 0.5·(0, 2) = (0.5, 1.5).

**"bank street".** The scores are again equal, so the output is 0.5·(1, 1) + 0.5·(2, 0) = (1.5, 0.5).

The same input vector for "bank" leaves the layer as two different vectors: one moved towards "river", one towards "street". (Checked with NumPy.) That is a **contextual** representation. A real model stacks many layers, so later layers can resolve meanings that depend on longer chains of words.

## Why three matrices?

With the identity in place of W_Q and W_K, two problems show up.

1. **Symmetry.** The score of a with b equals the score of b with a. Real relations are often one-way: an adjective should look at its noun, but the noun may need to look elsewhere. With W_Q ≠ W_K, the score q_a · k_b differs from q_b · k_a.
2. **Self-matching.** A vector's dot product with itself is its squared length. By the Cauchy-Schwarz inequality, x · y ≤ |x|·|y|, so another token can only score higher if it is longer. Tokens would often attend mostly to themselves and learn little from the others. (In the "bank" example the tie is exact: bank · river = bank · bank = 2.)

Separate W_V lets the model pass on different information from what it matches on: "is a noun" may be the key, and the word's meaning the value.

## Many heads, many relations

One head computes one set of weights per token. The deck's multi-head slide says "heads work independently": each head has its own W_Q, W_K and W_V of a smaller size, so one head can track, for example, the subject of a verb while another tracks the previous word. Week 46, lesson 2 shows the split and the merge.

## Summary

- Query: what a token looks for; key: what it offers to be matched on; value: what it passes on.
- Self-attention gives "bank" different vectors next to "river" and "street": contextual representations.
- Separate W_Q and W_K make scores one-way and keep tokens from matching mostly themselves; W_V separates matching from content.
- Each head has its own projections and can learn its own relation.
