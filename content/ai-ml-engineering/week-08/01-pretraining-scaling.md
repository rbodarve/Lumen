---
id: w08-01-pretraining-scaling
title: "Pretraining and scaling laws"
week: 8
order: 1
minutes: 50
objectives:
  - describe the stages that turn raw web text into a pretraining corpus
  - use the compute rule $C \approx 6ND$ and estimate GPU-hours for a training run
  - explain scaling laws and the Chinchilla compute-optimal ratio
  - estimate the memory needed to train and to serve a model
  - judge when pretraining, fine-tuning or prompting is the right tool
sources:
  - {id: fsdl-train-your-own-llm, scope: "Whole talk: what it takes to train an LLM in practice", page: 1}
  - {id: lilog-scaling-laws, scope: "Kaplan scaling laws; Chinchilla and compute-optimal training on p.6", page: 4}
verified: true
---
# Pretraining and scaling laws

Week 7 built a language model and trained it on a page of text. **Pretraining** is the same loop run on
trillions of tokens with thousands of GPUs. You will almost certainly never do it, but you need its
arithmetic: it explains what models cost, why they have the sizes they do, what fits on your hardware, and
when fine-tuning is worth it.

## The data pipeline

A pretraining corpus is built, not collected:

1. **Crawl / gather**: web crawls (Common Crawl), code, books, papers, curated datasets.
2. **Extract and clean**: strip HTML, boilerplate and navigation.
3. **Filter for quality**: language identification, heuristics (length, symbol ratios), classifier-based
   filtering, removal of toxic or personal data.
4. **Deduplicate**: exact and near-duplicate removal, which measurably improves quality and prevents
   memorisation of repeated text.
5. **Decontaminate**: remove documents overlapping evaluation benchmarks (otherwise your eval scores are leakage, week 5).
6. **Tokenize and pack** into fixed-length sequences.

Data quality matters as much as quantity, and it's where most of the practical effort goes. A modern run
uses 10-30 trillion tokens after all this filtering.

## The compute rule: $C \approx 6ND$

Training FLOPs ≈ 6 × parameters × tokens. (Forward is about $2N$ per token, backward about $4N$: week 6's
"backward costs twice forward".)

An 8B model on 15T tokens: $6 \times 8\times10^9 \times 15\times10^{12} = 7.2\times10^{23}$ FLOPs.

An H100 does roughly $10^{15}$ dense bf16 FLOP/s at peak; real runs achieve perhaps 30-50% of that. At 40%:

$$\frac{7.2\times10^{23}}{4\times10^{14}} = 1.8\times10^9 \text{ seconds} = 500{,}000 \text{ GPU-hours} \approx 21{,}000 \text{ GPU-days}$$

Meta reported about 1.3M H100-hours for Llama 3 8B, so this back-of-the-envelope lands within a factor of
about 2.5: right order of magnitude, which is what napkin math is for. At a rough $2-3 per GPU-hour,
that's a few million dollars for a *small* model, before the failed runs.

## Scaling laws and Chinchilla

Loss falls **predictably** as a power law in parameters, data and compute. That predictability is why
labs can justify huge runs: you fit the curve on small models and extrapolate.

Given a fixed compute budget, how should you split it between model size and tokens? The **Chinchilla**
result (2022): roughly **20 tokens per parameter**.

| Model | Parameters | Tokens | Tokens per parameter |
|---|---|---|---|
| GPT-3 (2020) | 175B | 300B | 1.7 (badly undertrained) |
| Chinchilla (2022) | 70B | 1.4T | 20 (compute-optimal) |
| Llama 3 8B (2024) | 8B | 15T | 1,875 |

Llama 3 is far past "compute-optimal", deliberately. Chinchilla optimises *training* compute, but a model
that will serve billions of requests should be small and cheap at **inference**, so it pays to overtrain a
small model. That's the trend behind today's capable 7-8B models, and it's why small open models keep
improving.

## Memory: what fits where

**Serving** needs about `parameters × bytes-per-parameter`:

| Precision | Bytes | 7B | 70B |
|---|---|---|---|
| bf16 | 2 | 14 GB | 140 GB |
| int8 | 1 | 7 GB | 70 GB |
| int4 | 0.5 | 3.5 GB | 35 GB |

Plus the KV cache (lesson 2). On a 4 GB GPU, a 7B model at 4-bit leaves almost no room for anything else, so
3-4B models are the realistic limit. CPU inference works too, just more slowly.

**Full fine-tuning** with AdamW needs roughly **16 bytes per parameter**: 2 (bf16 weights) + 2 (gradients)
+ 4 (fp32 master copy) + 8 (Adam's two moments in fp32), plus activations. That's about 112 GB for a 7B
model: several data-centre GPUs. This number is the reason LoRA exists (lesson 4).

## So what should you actually do?

| Need | Tool | Cost |
|---|---|---|
| new capability, new language, new modality, from scratch | pretraining | millions |
| a base model to follow your format, style or domain conventions | fine-tuning (LoRA) | tens to hundreds of dollars |
| the model needs facts it wasn't trained on | retrieval (RAG, week 9) | cheap, and updatable |
| a different behaviour in a known situation | prompting (week 9) | free |

Most product problems are the bottom two rows. Pretraining is a supplier's job; your job is to use its
output well, and the arithmetic above tells you what your supplier is charging for.

## Summary

- Pretraining data is crawled, cleaned, quality-filtered, deduplicated, decontaminated, tokenized and packed.
- Training compute ≈ $6ND$; divide by (GPU FLOP/s × utilisation) for GPU-hours.
- Loss follows predictable scaling laws; Chinchilla's compute-optimal ratio is ~20 tokens per parameter.
- Models are now deliberately overtrained (Llama 3 8B: 1,875 tokens per parameter) to be cheap at inference.
- Serving: ~2 bytes per parameter in bf16, 0.5 at int4. Full AdamW fine-tuning: ~16 bytes per parameter.

**Read next:** the FSDL "Train your own LLM" talk; Lilian Weng on scaling laws (optional).
