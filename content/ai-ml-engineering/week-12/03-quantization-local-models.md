---
id: w12-03-quantization-local-models
title: "Quantization and local models"
week: 12
order: 3
minutes: 50
objectives:
  - explain what quantization does and the symmetric/asymmetric distinction
  - map bit widths to memory and to quality loss
  - work out what fits on a given GPU, including the KV cache
  - run a local model with Ollama and choose its context length deliberately
  - decide when local inference beats an API
sources:
  - {id: grootendorst-quantization, scope: "Common data types and memory constraints", page: 8}
  - {id: grootendorst-quantization, scope: "Symmetric quantization", page: 10}
  - {id: grootendorst-quantization, scope: "Asymmetric quantization; range mapping, clipping and calibration", page: 14}
  - {id: grootendorst-quantization, scope: "Post-training quantization: dynamic and static", page: 20}
  - {id: grootendorst-quantization, scope: "The realm of 4-bit quantization", page: 23}
  - {id: grootendorst-quantization, scope: "Quantization-aware training; the 1-bit and 1.58-bit work", page: 28}
  - {id: ollama-docs, scope: "Get started, chat, REST API, Modelfile reference", page: 1}
  - {id: umar-quantization, scope: "Video walkthrough of quantization (online; this one has no offline transcript)"}
verified: true
---
# Quantization and local models

Week 8 gave the memory arithmetic: a 7B model needs ~14 GB in bf16, and your laptop GPU has 4 GB.
**Quantization** is what closes that gap, and it's the reason useful models run on consumer hardware at all.

## What quantization is

Store each weight in fewer bits. A weight is a float; instead of 16 bits, keep 8 or 4, with a scale factor
that maps the small integer range back onto the original range of values.

- **Symmetric**: the range is centred on zero, so zero maps to zero. Simple, and a natural fit for weights.
- **Asymmetric**: the range has a separate zero-point, which fits distributions that aren't centred
  (activations after ReLU, for instance).

Two practical families:

- **Post-training quantization (PTQ)**: quantise an already-trained model. Cheap, no retraining, and what
  you'll use. Some variants need a small **calibration** set to choose good ranges.
- **Quantization-aware training (QAT)**: train with quantization simulated in the forward pass, so the
  model learns weights that survive it. Better quality, much more expensive.

## What each bit width costs you

| Precision | Bytes/param | 7B model | Typical quality |
|---|---|---|---|
| fp32 | 4 | 28 GB | reference, never needed for inference |
| bf16/fp16 | 2 | 14 GB | the usual baseline |
| int8 | 1 | 7 GB | close to baseline |
| int4 | 0.5 | 3.5 GB | noticeable but often acceptable; the sweet spot for local use |
| below 4-bit | <0.5 | <3.5 GB | degrades fast; active research (1-bit/1.58-bit work is promising, not routine) |

Quality loss isn't uniform: it shows up first on long-tail knowledge, careful reasoning and code, and
barely at all on simple classification or chat. Which means **you have to evaluate it** (week 11) on
*your* task, not trust a benchmark table.

## What actually fits on your GPU

Weights aren't the whole story. Budget:

```text
VRAM needed ≈ weights + KV cache + activations + framework overhead
```

The KV cache is the part people forget (week 8): 128 KB per token for a Llama-3-8B-shaped model means a
4,000-token conversation is another 0.5 GB. For your **4 GB** card:

| Model | int4 weights | + 4k KV | Verdict |
|---|---|---|---|
| 1B | 0.5 GB | ~0.6 GB | comfortable |
| 3B | 1.5 GB | ~2.0 GB | comfortable |
| 4B | 2.0 GB | ~2.6 GB | the edge: fits only with a small context |
| 7-8B | 3.5-4 GB | 4.0 GB+ | doesn't fit; offload to CPU and it crawls |

These are ideal sizes. Real "4-bit" files are bigger, because some parts stay at higher precision: the common `Q4_K_M` format
averages nearly 5 bits per weight. In Ollama's library a 3B model is about 2.0 GB, a 4B 2.5 GB and an 8B 4.9 GB. Add roughly
0.5-1 GB for activations and the framework too.
The KV column uses each model's *own* shape, not a flat 128 KB per token: KV per token scales with layers
× KV heads × head dimension, so a 1B model costs roughly 32 KB per token and a 3B one roughly 112 KB.
(The exercise uses 128 KB as its default, which is the 8B figure — pass a smaller rate for smaller models.)

So: 1-3B models on the GPU (4B at the edge), larger ones on the CPU at a few tokens per second, or rent a GPU by the hour
when you need one. That's a real constraint, and it's also why "which model can I actually run?" is a
memory-arithmetic question, not a taste question.

## Running one with Ollama

Ollama wraps llama.cpp and handles the download, the quantised format (GGUF) and a local server:

```bash
ollama run llama3.2:3b            # pull if needed (about 2 GB), then chat
ollama pull qwen3:4b              # just fetch (about 2.5 GB)
ollama list                       # what's installed, with sizes
ollama ps                         # what's loaded, and how much of it is on the GPU
```

Check the size on the model's page before you pull. A name without a tag gets the default size, which can be far too big:
plain `gemma4` is more than 6 GB.

It exposes a REST API on `localhost:11434`, and there are Python and JavaScript clients; a `Modelfile`
lets you pin a system prompt and parameters into a named local model.

**Set the context length deliberately.** A larger context costs KV-cache memory (the table above), and
the default is small: 4k tokens on a GPU with less than 24 GB. If the start of a long prompt seems to be silently ignored,
the context setting is the first thing to check. Three ways to set it:

- in a chat: `/set parameter num_ctx 8192`
- per model: `PARAMETER num_ctx 8192` in a Modelfile (or `num_ctx` in the API's `options`)
- for the whole server: `OLLAMA_CONTEXT_LENGTH=8192 ollama serve`

Then run `ollama ps`. If part of the model moved to the CPU, the context is too large for your card.

**A note for this course:** Lumen stays offline, so none of this runs as part of a lesson. When you do
try it, remember the 4 GB ceiling above, and that a quantised 3B model is a genuinely useful tool for
classification, extraction and drafting, even though it won't match a frontier API on reasoning.

## When local beats an API

| Reason | Why it wins locally |
|---|---|
| **Privacy** | data never leaves the machine; no provider agreement needed |
| **Cost at volume** | fixed hardware cost instead of per-token; high-volume simple tasks pay off fastest |
| **Offline / air-gapped** | works with no network at all |
| **Latency floor** | no network round trip; small models on GPU can beat an API's TTFT |
| **Control** | pinned weights, no silent model updates breaking your evals |

And when it doesn't: frontier-level reasoning, very long contexts, multimodal work, spiky traffic (idle
hardware is wasted), and any case where you'd rather not operate a service.

## Summary

- Quantization stores weights in fewer bits with a scale (symmetric or asymmetric); PTQ is cheap and standard, QAT is better and costly.
- bf16 2 bytes/param, int8 1, int4 0.5; quality degrades first on rare knowledge, reasoning and code — evaluate on your task.
- Fitting = weights + KV cache + activations + overhead; on a 4 GB card that means 1-3B models at int4, with 4B at the edge. Real 4-bit files average nearly 5 bits per weight.
- Ollama (`run`, `pull`, `list`, REST API, Modelfile) runs GGUF models locally; set the context length deliberately (`num_ctx`, default 4k on small GPUs) and check with `ollama ps`.
- Local wins for privacy, volume, offline, latency floor and control; APIs win for frontier reasoning, long contexts and spiky traffic.

**Read next:** Maarten Grootendorst's "A Visual Guide to Quantization"; the Ollama docs (get started, API, Modelfile).
