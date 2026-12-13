---
id: w08-02-modern-llm-architecture
title: "A modern LLM architecture"
week: 8
order: 2
minutes: 50
objectives:
  - list the changes from GPT-2 to a Llama-style model and the reason for each
  - implement RMSNorm and a SwiGLU feed-forward network
  - explain rotary position embeddings and grouped-query attention
  - compute KV cache size and see why it limits long-context serving
  - account for a real model's parameters from its config
sources:
  - {id: umar-llama-explained, scope: "Whole video: RMSNorm, RoPE, SwiGLU, grouped-query attention, KV cache (online)"}
  - {id: fsdl-llm-foundations, scope: "Notable LLMs: BERT, T5, GPT, Chinchilla, LLaMA (architecture variations)", page: 12}
verified: true
---
# A modern LLM architecture

Week 7's transformer block is GPT-2's, from 2019. Today's open-weight models (Llama, Mistral, Qwen,
Gemma) share a slightly different recipe. Every change is small, and each one is there for a concrete
reason: stability, quality per parameter, or serving cost.

## What changed since GPT-2

| GPT-2 (2019) | Llama-style (2024-2026) | Why |
|---|---|---|
| LayerNorm | **RMSNorm** | same effect, fewer operations (no mean subtraction, no bias) |
| learned absolute positions | **RoPE** (rotary) | encodes *relative* position; extends to longer contexts |
| GELU MLP, 2 matrices | **SwiGLU**, 3 matrices | better quality per parameter |
| multi-head attention | **grouped-query attention** | 4-8× smaller KV cache when serving |
| biases everywhere | **no biases** in linear layers | they add little; removing them is simpler and slightly faster |

One thing did *not* change: both use **pre-norm** (normalise before each sub-layer), which trains more stably than the
post-norm of the original 2017 transformer.

## RMSNorm

LayerNorm subtracts the mean, divides by the standard deviation, then scales and shifts. **RMSNorm**
skips the centring:

$$\text{RMSNorm}(x) = \frac{x}{\sqrt{\frac{1}{d}\sum_i x_i^2 + \epsilon}} \odot \mathbf{g}$$

One learned vector $\mathbf{g}$, no bias, no mean. In PyTorch this is `nn.RMSNorm(d)`, and the two-line
version matches it exactly (exercise 1).

## SwiGLU

GPT-2's MLP is `Linear(d, 4d) → GELU → Linear(4d, d)`. A **gated** MLP uses three matrices, where one
branch gates the other:

$$\text{SwiGLU}(x) = \big(\text{SiLU}(xW_1) \odot xW_3\big)W_2, \qquad \text{SiLU}(z) = z\,\sigma(z)$$

The gate lets the network suppress or pass each hidden unit depending on the input. Because there are
three matrices instead of two, the hidden size is cut to about $\frac{8}{3}d$ to keep the parameter count
similar. Llama 3 8B uses $d = 4096$ with hidden size 14,336, giving 176.2M parameters per MLP.

## Rotary position embeddings (RoPE)

Instead of adding a position vector to the input, RoPE **rotates** each pair of dimensions in the query and
key vectors by an angle proportional to the token's position. The dot product between a query at position
$m$ and a key at position $n$ then depends only on $m - n$: relative position, built into attention itself.

Practical consequences: nothing is learned (no position table to run out of), it behaves sensibly a bit
beyond the trained length, and context can be extended by rescaling the rotation frequencies (as done for
Llama 3's 128k-token version).

## Grouped-query attention and the KV cache

Generating token by token, you'd recompute the keys and values of the whole prompt at every step. The **KV
cache** stores them instead. Its size:

$$\text{bytes} = 2 \times L \times H_{kv} \times d_\text{head} \times \text{bytes per value} \times \text{tokens}$$

(2 for K and V; $L$ layers; $H_{kv}$ key/value heads.)

**Grouped-query attention (GQA)** keeps all the query heads but shares one set of keys and values among
several of them. Llama 3 8B has 32 query heads and 8 KV heads:

| | KV per token | 8k context | 128k context |
|---|---|---|---|
| full MHA (32 KV heads) | 512 KB | 4.3 GB | 69 GB |
| GQA (8 KV heads) | **128 KB** | 1.07 GB | 17.2 GB |

The cache is per *sequence*, so serving 50 users at 8k context needs 50 copies. That's why GQA (or
another cache-saving design) is now common, why long contexts are expensive to serve, and why the KV cache is the target of so much
inference engineering (paged attention, cache quantisation, sliding windows).

## Accounting for a real model

Llama 3 8B's config: $d$ = 4096, 32 layers, 32 heads (head dim 128), 8 KV heads, MLP hidden 14,336,
vocabulary 128,256, no weight tying.

| Part | Count |
|---|---|
| attention per layer ($W_Q$ 4096² + $W_K$, $W_V$ 4096×1024 each + $W_O$ 4096²) | 41.9M |
| MLP per layer (3 × 4096 × 14,336) | 176.2M |
| per layer (+ 2 RMSNorms) | 218.1M |
| 32 layers | 6.98B |
| embeddings + output head (2 × 128,256 × 4096) | 1.05B |
| **total** | **8.03B** |

About 70% of the parameters are in the feed-forward layers, and the vocabulary now costs a full
billion parameters, which is why small models often share ("tie") the input and output embeddings.

## Summary

- Llama-style = pre-norm + RMSNorm + RoPE + SwiGLU + GQA, no biases.
- RMSNorm: normalise by root-mean-square, one learned scale vector.
- SwiGLU: $(\text{SiLU}(xW_1) \odot xW_3)W_2$, hidden ≈ $\frac{8}{3}d$.
- RoPE rotates queries and keys by position, giving relative positions and extendable context.
- KV cache bytes = $2 L H_{kv} d_\text{head} \times$ bytes × tokens; GQA cuts it 4× for Llama 3 8B (128 KB per token).
- Parameters: about $13d^2$ per layer in Llama 3 8B, mostly MLP, plus a big embedding table.

**Watch / read next:** Umar Jamil's "Llama explained" (online); the FSDL LLM foundations lecture.
