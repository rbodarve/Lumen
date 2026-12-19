---
id: w07-02-seq2seq-and-attention
title: "Attention: from the seq2seq bottleneck to queries, keys and values"
week: 7
order: 2
minutes: 45
objectives:
  - explain the information bottleneck of an encoder-decoder RNN
  - describe attention as a soft lookup with queries, keys and values
  - compute scaled dot-product attention with two matrix products and a softmax
  - explain why the scores are divided by the square root of the key size
sources:
  - {id: dlai-slides-nlp, scope: "C4_W1.pdf p. 2-12 (seq2seq and the information bottleneck), p. 21-33 (queries, keys, values and alignment)"}
verified: false
---
# Attention: from the seq2seq bottleneck to queries, keys and values

Attention is the central idea of the transformer. It was invented to fix one weakness of an older translation model. This lesson starts
with that weakness, because it shows what attention is for.

> **Missing offline part.** The short course *Attention in Transformers: Concepts and Code in PyTorch* (dlai-attention-transformers,
> 1.3 h) covers this lesson and the next one, with PyTorch code. It is online only: stream it on deeplearning.ai. Its lab notebooks are
> not on disk. If the course lab offers File > Download, save them into `library/deeplearning-ai/attention-transformers/`.

## Seq2seq and its bottleneck

**Neural machine translation** maps a sentence in one language to a sentence in another: "It's time for tea" to "C'est l'heure du thé"
(C4_W1.pdf p. 4). The **seq2seq** model (Google, 2014) does this with two recurrent networks, usually LSTMs or GRUs (p. 5-8):

```
 It's  time  for  tea                     <sos>  C'est  l'heure  du
   |     |     |    |                        |      |       |      |
 [LSTM]→[LSTM]→[LSTM]→[LSTM] ── h4 ──→ [LSTM]→[LSTM]→[LSTM]→[LSTM]
          encoder                 (one vector)      decoder
                                                C'est l'heure du  thé
```

The encoder reads the input one word at a time. Its final hidden state $h_4$ must hold the meaning of the whole sentence. The decoder
starts from $h_4$ and writes the output one word at a time.

The weak point is $h_4$: a **fixed-size** vector for a sentence of **any length** (p. 9-10). A short sentence fits. A long one does not,
so translation quality drops as sentences get longer. This is the **information bottleneck**.

## The fix: let the decoder look back

The encoder computes a hidden state for every input word: $h_1, h_2, h_3, h_4$. Why throw away all but the last? Attention keeps them all
(p. 11-12). At each output step, the decoder chooses which input states matter now. To write `l'heure`, it should look mostly at `time`.

## Queries, keys and values

Attention is a **soft lookup** in a table (p. 23-25):

- the **query** is what you are looking for: the decoder's current state (`l'heure`);
- each **key** is a label to compare with the query: one per input word;
- each **value** is the content returned for that key.

A dictionary lookup returns the value of the one key that matches exactly. Attention compares the query with *every* key, turns the
similarities into weights that add up to 1, and returns the **weighted sum of all values**.

## Scaled dot-product attention

With the queries, keys and values stacked as rows of matrices $Q$, $K$ and $V$ (Vaswani et al., 2017; C4_W1.pdf p. 26-30):

$$\text{Attention}(Q, K, V) = \operatorname{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right) V$$

1. $QK^\top$: the dot product of every query with every key. Row $i$ holds the similarities of query $i$ to all keys.
2. Divide by $\sqrt{d_k}$, where $d_k$ is the length of a key vector.
3. Softmax along each row: the weights of one query are positive and add up to 1.
4. Multiply by $V$: each output row is a weighted sum of the value rows.

"Just two matrix multiplications and a softmax" (p. 30). That is why attention runs so well on GPUs.

```python
import numpy as np

def attention(Q, K, V):
    scores = Q @ K.T / np.sqrt(K.shape[1])
    w = np.exp(scores - scores.max(axis=1, keepdims=True))   # subtract the max: no overflow
    w /= w.sum(axis=1, keepdims=True)
    return w @ V, w

K = np.array([[1., 0], [0, 2], [0, 0], [-1, 1]])   # keys for: it's, time, for, tea
V = np.eye(4)                                       # values: one-hot, so the output shows the weights
Q = np.array([[0., 2], [-2, 1]])                    # queries for: l'heure, thé
out, w = attention(Q, K, V)
print(w.round(3))
# [[0.043 0.735 0.043 0.179]     l'heure looks mostly at "time"
#  [0.018 0.3   0.073 0.609]]    thé looks mostly at "tea"
```

The weight matrix is called the **alignment**: rows are output words, columns are input words (p. 31). Similar words get large weights.
The alignment need not be diagonal. A language that puts the adjective after the noun simply gets crossing weights. This flexibility is
why attention works for languages with different word order (Bahdanau et al., 2015; p. 32).

### Why divide by $\sqrt{d_k}$?

If the parts of $q$ and $k$ are independent with variance 1, the dot product $q \cdot k$ is a sum of $d_k$ terms with variance 1. Its
standard deviation is $\sqrt{d_k}$. A test with random vectors gave standard deviations of 2.0, 8.1 and 22.6 for $d_k$ = 4, 64 and 512.
Large scores push the softmax into saturation: one weight near 1, the rest near 0, and gradients near 0. Dividing by $\sqrt{d_k}$
brings the standard deviation back to about 1 for every $d_k$. The slides only say the scaling "improves performance" (C4_W2.pdf p. 26);
this is the reason.

## Summary

- Seq2seq squeezes a whole sentence into one fixed-size vector: the information bottleneck. Long sentences suffer.
- Attention keeps every encoder state and lets each decoder step weigh them.
- Query = what you look for, key = what you compare with, value = what you get back.
- $\operatorname{softmax}(QK^\top/\sqrt{d_k})\,V$: similarities, scaled, turned into weights that sum to 1, then a weighted sum of values.
- The scaling keeps the scores near unit variance, so the softmax does not saturate.
