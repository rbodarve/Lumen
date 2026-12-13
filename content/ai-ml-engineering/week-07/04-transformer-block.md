---
id: w07-04-transformer-block
title: "Multi-head attention and the transformer block"
week: 7
order: 4
minutes: 55
objectives:
  - explain why attention is split into several heads, and how the split is implemented
  - describe positional encodings, and why they're needed
  - "assemble a transformer block: attention, feed-forward, residuals and layer norm"
  - distinguish encoder-only, decoder-only and encoder-decoder models
  - count a model's parameters and say where they live
sources:
  - {id: eyan-attention, scope: "Why have multiple attention heads? Why multiple layers? Why skip connections?", page: 2}
  - {id: fsdl-llm-foundations, scope: "Transformer decoder overview; skip connections, layer norm and feed-forward on p.9-10", page: 4}
  - {id: umar-attention-is-all-you-need, scope: "Multi-head attention, positional encoding, encoder and decoder (online)"}
verified: true
---
# Multi-head attention and the transformer block

Lesson 3 built one attention operation. A transformer runs many of them side by side (**heads**), wraps
them with a small feed-forward network, residual connections and normalisation to make a **block**, and
then stacks dozens of those blocks. That's the whole architecture.

## Multi-head attention

One attention head produces one weighted average, so it can follow one kind of relationship at a time.
Real sentences have several at once: which noun a pronoun refers to, which verb governs which object,
which earlier sentence a topic came from.

**Multi-head attention** splits the model dimension $d$ into $h$ heads of size $d/h$, runs attention in each
independently, then concatenates the results and mixes them with one more linear layer:

$$\text{MHA}(X) = \text{concat}(\text{head}_1, \dots, \text{head}_h)\,W_O, \qquad \text{head}_i = \text{Attention}(XW_Q^i, XW_K^i, XW_V^i)$$

The cost is the same as one big head, since each head works in a smaller space. In code, the split is a
reshape:

```python
import torch
from torch import nn
import torch.nn.functional as F

class MultiHeadAttention(nn.Module):
    def __init__(self, d_model, n_heads):
        super().__init__()
        self.h, self.dk = n_heads, d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model)      # all three projections at once
        self.out = nn.Linear(d_model, d_model)

    def forward(self, x):                                # x: (batch, seq, d_model)
        B, T, D = x.shape
        q, k, v = self.qkv(x).split(D, dim=2)
        # (B, T, D) -> (B, heads, T, dk): each head gets its own slice of the dimension
        q, k, v = [t.view(B, T, self.h, self.dk).transpose(1, 2) for t in (q, k, v)]
        o = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        return self.out(o.transpose(1, 2).reshape(B, T, D))
```

Interpretability research finds heads specialising in recognisable jobs (previous-token heads,
duplicate-token heads, "induction heads" that continue a repeated pattern), though most heads do
something less tidy. GPT-2 small uses 12 heads of 64 dimensions; large models often use **grouped-query
attention**, where several query heads share one set of keys and values to shrink the KV cache.

## Positional encodings

Attention ignores order (lesson 3), so position must be added. Two families:

- **Absolute:** add a position vector to each token embedding, either a fixed pattern of sines and cosines of
  different frequencies (the original paper) or a learned table of one vector per position (GPT-2). A learned
  table can't handle positions beyond its size.
- **Relative / rotary (RoPE):** rotate the query and key vectors by an angle proportional to their position, so
  the dot product between two tokens depends on their *distance*. This is what Llama and most current models
  use, and it extends to longer contexts more gracefully.

## The block

```python
class Block(nn.Module):
    def __init__(self, d_model, n_heads):
        super().__init__()
        self.ln1 = nn.LayerNorm(d_model)
        self.attn = MultiHeadAttention(d_model, n_heads)
        self.ln2 = nn.LayerNorm(d_model)
        self.mlp = nn.Sequential(nn.Linear(d_model, 4 * d_model), nn.GELU(),
                                 nn.Linear(4 * d_model, d_model))

    def forward(self, x):
        x = x + self.attn(self.ln1(x))       # communication between positions
        return x + self.mlp(self.ln2(x))     # computation within each position
```

Three ingredients, each with a reason:

- **The feed-forward network (MLP)** is applied to each position separately, with a hidden size of about 4×
  the model dimension. Attention moves information *between* positions; the MLP *processes* it. It holds about
  two thirds of a transformer's parameters, and there's evidence much factual knowledge lives here.
- **Residual connections** (`x + ...`) let gradients flow straight through dozens of layers (week 6's vanishing
  gradients) and let each block make a small edit to a shared "residual stream" rather than rebuilding the
  representation.
- **Layer normalisation** standardises each token's vector (mean 0, SD 1, then a learned scale and shift),
  keeping activations in a sane range. Modern models apply it *before* each sub-layer (**pre-norm**, as above),
  which trains more stably than the original post-norm design. Llama-style models use RMSNorm, a cheaper variant.

## Three architectures

| Family | Attention | Trained to | Used for |
|---|---|---|---|
| **Encoder-only** (BERT) | bidirectional | fill in masked tokens | embeddings, classification, retrieval (week 9) |
| **Decoder-only** (GPT, Llama, Claude) | causal | predict the next token | generation, chat: nearly all LLMs today |
| **Encoder-decoder** (T5, original transformer) | encoder bidirectional, decoder causal + cross-attention | map one sequence to another | translation, some summarisation |

## Where the parameters are

For a decoder-only model with vocabulary $V$, context $C$, dimension $d$ and $L$ layers:

- embeddings: $Vd$ (+ $Cd$ for learned positions)
- per block: $4d^2$ for attention (Q, K, V, output) + $8d^2$ for the MLP (two layers of $4d$), plus biases and norms
- so roughly $12 d^2$ per block: **the MLP is two thirds**

GPT-2 small ($V$ = 50,257, $C$ = 1,024, $d$ = 768, $L$ = 12, 12 heads): one block is 7,087,872 parameters and the whole
model is 124.4M, the famous "124M" figure (its output layer reuses the embedding matrix, a trick called weight tying).
Scaling $d$ and $L$ from here, with the same block, is how you get to 8B and beyond.

## Summary

- Multi-head attention splits $d$ into $h$ smaller attention operations, concatenates them and mixes with $W_O$.
- Positions must be injected: absolute (sinusoidal or learned) or rotary/relative (RoPE, now standard).
- Block = pre-norm + attention + residual, then pre-norm + MLP (4× hidden) + residual.
- Attention communicates between positions; the MLP computes within a position and holds most parameters.
- Encoder-only for understanding and embeddings, decoder-only for generation, encoder-decoder for sequence-to-sequence.
- Roughly $12d^2$ parameters per block; GPT-2 small = 124M.

**Read / watch next:** Eugene Yan on heads, layers and skip connections; the FSDL LLM foundations lecture; Umar Jamil's walkthrough (online).
