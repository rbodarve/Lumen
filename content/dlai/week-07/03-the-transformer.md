---
id: w07-03-the-transformer
title: "The transformer: self-attention, masking, multiple heads and the decoder"
week: 7
order: 3
minutes: 50
objectives:
  - name the three ways attention is used in a transformer
  - apply a causal mask so that no position attends to the future
  - explain multi-head attention and its usual dimensions
  - explain why a transformer needs positional encoding
  - trace one decoder block from input embedding to output probabilities
sources:
  - {id: dlai-slides-nlp, scope: "C4_W2.pdf p. 7-15 (transformer overview), p. 24-51 (scaled dot-product, masked and multi-head attention, the decoder)"}
verified: false
---
# The transformer: self-attention, masking, multiple heads and the decoder

Lesson 2 added attention to a recurrent network. The transformer (Vaswani et al., 2017, "Attention Is All You Need") goes one step
further: it drops the recurrent network and keeps only attention. This lesson builds the transformer from the pieces of lesson 2.

> **Missing offline part.** The online course dlai-attention-transformers codes self-attention, masked self-attention and multi-head
> attention in PyTorch. Its labs are not on disk (see lesson 2). The NumPy exercises below cover the same ideas.

## Why drop the RNN?

An RNN has three problems (C4_W2.pdf p. 15):

1. **No parallel computing.** Word 5 needs the hidden state of word 4, so the words are processed one after another.
2. **Loss of information** in long sequences, as in the bottleneck of lesson 2.
3. **Vanishing gradients** over many time steps.

Attention connects every position with every other position in one step. All positions are computed at once, which suits GPUs (p. 14).

## Three ways to use attention

The same formula, $\operatorname{softmax}(QK^\top/\sqrt{d_k})\,V$, is used in three ways. Only the source of $Q$, $K$ and $V$ changes
(p. 32-34):

| Kind | Queries from | Keys and values from | Where |
|---|---|---|---|
| encoder-decoder attention | the output sentence | the input sentence | decoder of a translation model (lesson 2) |
| self-attention | a sentence | the **same** sentence | encoder: each word gathers context from all words |
| masked self-attention | a sentence | the same sentence, **earlier positions only** | decoder: a word may not see the words after it |

Self-attention gives each word a vector that depends on its sentence (p. 11). In "the bank of the river", the vector of `bank` takes in
`river`. This is the contextual vector that CBOW could not give (lesson 1).

## The causal mask

A decoder writes text one word at a time. During training it sees the whole target sentence at once, so it must be stopped from looking
ahead: predicting word 3 while seeing word 3 is cheating. The fix is a **mask** added to the scores before the softmax (p. 35):

$$\operatorname{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M\right) V, \qquad
M = \begin{pmatrix} 0 & -\infty & -\infty \\ 0 & 0 & -\infty \\ 0 & 0 & 0 \end{pmatrix}$$

$e^{-\infty} = 0$, so every weight on a future position is exactly 0. The rest of each row still sums to 1. Row 1 can only attend to
itself. In code, use a large negative number such as $-10^9$ or `-np.inf`; both give zero weights.

## Multi-head attention

One attention computes one set of weights: one idea of "what is related". **Multi-head attention** runs $h$ attentions in parallel
(p. 39-41). Each head $i$ first projects the queries, keys and values with its own learned matrices $W_i^Q$, $W_i^K$ and $W_i^V$. Each
head can learn a different relation: one head may link a pronoun to its noun, another a verb to its object.

```
 Q, K, V ──→ [Linear W_1] → attention → head 1 ─┐
         ──→ [Linear W_2] → attention → head 2 ─┼→ concatenate → [Linear W^O] → output (d_model)
         ──→   ...                     head h ─┘
```

The usual sizes are $d_k = d_v = d_{\text{model}}/h$ (p. 41). With $d_{\text{model}} = 512$ and $h = 8$, each head works with vectors
of size 64. The $h$ heads together cost about the same as one head of full size (p. 42), and the heads run in parallel.

## Positional encoding

Attention treats its input as a **set**: shuffle the words, and each word gets the same weights, only in a different row. "Dog bites
man" and "man bites dog" would look the same. The transformer adds a **positional encoding** to each word embedding (p. 13). The
original paper uses sines and cosines of different frequencies:

$$PE_{(pos,\,2i)} = \sin\!\left(\frac{pos}{10000^{2i/d}}\right), \qquad PE_{(pos,\,2i+1)} = \cos\!\left(\frac{pos}{10000^{2i/d}}\right)$$

The slide shows four values per word. For `suis` (position 1) it gives 0.84, 0.0001, 0.52 and 1. The third value is $\cos(1)$, which
is **0.54**, not 0.52. The other values match $\sin(1) = 0.84$, $\cos(2) = -0.42$ and $\sin(2) = 0.91$. Many newer models use other
schemes, such as rotary position embeddings, but the reason is the same: attention alone does not know the order.

## The decoder, block by block

A GPT-style model is a stack of decoder blocks (C4_W2.pdf p. 45-50):

```
 tokens ─→ input embedding + positional encoding
             │
   ┌─────────▼──────────────────────────────┐
   │ masked multi-head self-attention       │
   │ add (residual) & layer norm            │   repeat N times
   │ feed-forward: Linear → ReLU → Linear   │
   │ add (residual) & layer norm            │
   └─────────┬──────────────────────────────┘
             ▼
   linear layer → softmax → probabilities of the next token
```

- **Add & norm:** each sub-layer's output is added to its input (a residual connection) and then normalized. The residual lets
  gradients flow through many blocks.
- **Feed-forward:** two linear layers with a ReLU, applied to each position separately. The slide says that most parameters are here
  (p. 45). With $d_{\text{model}} = 512$ and an inner size of 2048, the feed-forward layer has 2.1 million weights and the attention
  projections 1.0 million: two thirds are in the feed-forward layer.
- **Output:** a linear layer maps each position's vector to one score per vocabulary token, and the softmax turns the scores into
  probabilities. Training uses the cross-entropy loss on the next token (p. 51).

The full translation model of 2017 also has an encoder stack (self-attention without a mask) and encoder-decoder attention in each
decoder block. Lesson 4 shows how BERT keeps only the encoder and GPT keeps only the decoder.

## Summary

- The transformer replaces recurrence with attention: all positions are processed in parallel.
- Encoder-decoder attention, self-attention and masked self-attention use one formula with different sources of Q, K and V.
- The causal mask adds $-\infty$ to future scores, so their weights are 0.
- Multi-head attention: $h$ heads with their own projections, usually $d_k = d_v = d_{\text{model}}/h$, then concatenation and a linear layer.
- Positional encoding gives attention the word order. Slide p. 13 has $\cos(1) = 0.52$; the correct value is 0.54.
- A decoder block: masked multi-head attention, add & norm, feed-forward, add & norm. Repeat $N$ times, then linear and softmax.
