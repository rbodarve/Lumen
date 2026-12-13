---
id: w07-03-attention
title: "Attention"
week: 7
order: 3
minutes: 55
objectives:
  - explain the problem attention solves, compared with processing a sequence step by step
  - describe queries, keys and values, and what each one does
  - compute scaled dot-product attention, and say why the scaling is needed
  - apply a causal mask so a position can't see the future
  - reason about attention's cost and its consequences for context length
sources:
  - {id: eyan-attention, scope: "Whole post: what's the big deal about attention; query, key and value vectors", page: 1}
  - {id: fsdl-llm-foundations, scope: "The transformer architecture; masked multi-head attention on p.7", page: 4}
  - {id: umar-attention-is-all-you-need, scope: "Whole video walkthrough of the paper (online)"}
verified: true
---
# Attention

Attention is the mechanism behind every modern language model. The idea is simple: when building the
representation of a token, **look at the other tokens and take a weighted average of them**, with the
weights computed from the content itself.

## The problem it solves

Before 2017, sequences were processed with recurrent networks: read one token at a time, carrying a
hidden state. Two consequences:

- **A bottleneck.** Everything the model knows about the first 500 words has to fit in one fixed-size state, so
  early information fades.
- **No parallelism.** Step 500 can't start until step 499 finishes, which wastes GPUs.

Attention removes both: every position can read every other position directly, in one parallel operation.
"Attention Is All You Need" (2017) dropped recurrence entirely, and that made today's model sizes possible.

## Queries, keys and values

For each token, three vectors are computed from its current representation $\mathbf{x}$ by three learned matrices:

$$\mathbf{q} = \mathbf{x}W_Q \qquad \mathbf{k} = \mathbf{x}W_K \qquad \mathbf{v} = \mathbf{x}W_V$$

The database analogy: the **query** is what this token is looking for, the **key** is what each token offers,
and the **value** is what it actually contributes if selected. A pronoun's query might be "which noun do I
refer to?"; a nearby noun's key says "I'm a noun of this kind"; the value carries its meaning.

Matching is a dot product (week 3): similar direction, high score. Scores become weights through softmax
(week 4), and the output is the weighted sum of the values.

## Scaled dot-product attention

For a whole sequence at once, stack the vectors into matrices $Q, K, V$ of shape $(n, d)$:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^T}{\sqrt{d}}\right)V$$

```python
import numpy as np

def softmax(z):                                 # week 4's softmax, applied to each row separately
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def attention(Q, K, V):
    d = Q.shape[-1]
    scores = Q @ K.T / np.sqrt(d)               # (n, n): how much each token attends to each other
    weights = softmax(scores)                   # rows sum to 1
    return weights @ V, weights                 # (n, d)
```

Row $i$ of `weights` says how much token $i$ draws from each token, and row $i$ of the output is that
weighted mixture of values. (This matches `torch.nn.functional.scaled_dot_product_attention` exactly; PyTorch's
version is just faster and more memory-efficient.)

**Why divide by $\sqrt{d}$?** With $d$ = 64 or more, dot products of random vectors grow like $\sqrt{d}$, and
softmax of large scores saturates: it becomes nearly one-hot, and its gradient nearly zero. Compare
softmax([10, 0, 0]) = [0.9999, 0.00005, 0.00005] with softmax([100, 0, 0]), which is [1, 4e-44, 4e-44]. Scaling
keeps the scores in a range where softmax stays soft and gradients keep flowing.

**Self-attention** is the case where $Q$, $K$ and $V$ all come from the same sequence: the tokens look at each
other. **Cross-attention** takes queries from one sequence and keys/values from another (a decoder attending to
an encoder's output, or, in spirit, to retrieved documents).

## The causal mask

A language model predicts the next token, so position $i$ must not see positions after it, or the answer
would leak. Before the softmax, set those scores to $-\infty$, so their weights become exactly 0:

```python
mask = np.triu(np.ones((n, n), dtype=bool), 1)      # True strictly above the diagonal
scores = np.where(mask, -np.inf, scores)
```

The first row then attends only to itself (weight 1.0), the second to the first two, and so on. This is
what makes a **decoder-only** model (GPT-style, which is nearly all chat LLMs) trainable on all positions at
once: every position predicts its own next token, with the future hidden.

## Cost, and why context is expensive

The score matrix is $(n, n)$: attention costs $O(n^2 d)$ time and, in the naive form, $O(n^2)$ memory.
Doubling the context quadruples the attention work. That's why long contexts are costly, and why so much
engineering (FlashAttention's tiling, sliding windows, grouped-query attention, KV caching) targets exactly
this operation. At generation time, the **KV cache** stores past keys and values so each new token attends
without recomputing them.

A less obvious but important point: attention ignores order. Shuffle the input tokens and, without a mask, you get the same output
vectors, shuffled in the same way (the precise term is **permutation-equivariant**). The causal mask gives only a weak hint about order.
So order has to be injected separately, which is what positional encodings
do in the next lesson.

## Summary

- Attention lets every position read every other directly, in parallel: no recurrent bottleneck.
- Query = what I'm looking for; key = what I offer; value = what I contribute.
- $\text{softmax}(QK^T/\sqrt{d})V$; scaling keeps softmax from saturating and gradients from vanishing.
- A causal mask ($-\infty$ above the diagonal) hides the future, so all positions can train at once.
- Cost is quadratic in sequence length; attention itself ignores order, so positions must be encoded separately.

**Read / watch next:** Eugene Yan's "Some Intuition on Attention and the Transformer"; the FSDL LLM foundations lecture; Umar Jamil's paper walkthrough (online).
