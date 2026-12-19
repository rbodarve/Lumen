---
id: w23-01-serving-cheaply
title: "Serving models cheaply: cascades, sparsity, pruning and faster attention"
week: 23
order: 1
minutes: 45
objectives:
  - design a model cascade that sends easy queries to cheap models
  - explain contextual sparsity and mixture of experts as ways to run only part of a model
  - prune weights by magnitude times activation, per output row
  - name four ways to make attention cheaper for long inputs
  - explain why fewer generation steps make image and speech models faster
sources:
  - {id: tb-frugalgpt-a-method-to-cut-ai-costs-and-maintain-quality, scope: "Whole post"}
  - {id: tb-deja-vu-a-method-that-boosts-llm-speed-by-activating-only-essential-neural-parts, scope: "Whole post"}
  - {id: tb-efficiency-experts, scope: "Whole post (GLaM)"}
  - {id: tb-bigger-faster-transformers, scope: "Whole post (Switch Transformer)"}
  - {id: tb-researchers-devise-pruning-method-that-boosts-ai-speed, scope: "Whole post (Wanda)"}
  - {id: tb-high-accuracy-low-compute, scope: "Whole post (Gate Decorator)"}
  - {id: tb-honey-i-shrunk-the-network, scope: "Whole post"}
  - {id: tb-more-efficient-transformers, scope: "Whole post (BigBird)"}
  - {id: tb-the-transformation-continues, scope: "Whole post (linear attention)"}
  - {id: tb-sharper-attention, scope: "Whole post (Expire-Span)"}
  - {id: tb-transformer-speed-up-sped-up, scope: "Whole post (NesT)"}
  - {id: tb-selective-attention, scope: "Whole post"}
  - {id: tb-for-faster-diffusion-think-a-gan, scope: "Whole post"}
  - {id: tb-the-paella-model-for-fast-image-generation-explained, scope: "Whole post"}
  - {id: tb-text-to-speech-in-parallel, scope: "Whole post (FastSpeech)"}
  - {id: tb-build-once-run-anywhere, scope: "Whole post (once-for-all)"}
  - {id: tb-how-to-run-pilotnet-on-a-raspberry-pi-pico-microcontroller, scope: "Whole post"}
  - {id: tb-alphatensor-for-faster-matrix-multiplication-explained, scope: "Whole post"}
verified: false
---
# Serving models cheaply: cascades, sparsity, pruning and faster attention

A model is trained once and run millions of times. In production, the cost per request often matters more than the training bill.
This lesson collects the week's research on doing less work per request. The tricks fall into five groups: use a smaller model when
you can, run only part of the model, make the model smaller, make attention cheaper, and generate in fewer steps.

## 1. Use the expensive model only when needed: cascades

Most queries are easy. **FrugalGPT** lines up models from cheapest to most expensive. A small scorer model judges each answer; if the
score is high enough, the cascade stops, otherwise it asks the next model:

```
 query ─→ cheap model ─→ scorer ≥ threshold? ── yes ─→ answer
                              │ no
                              ▼
          mid model   ─→ scorer ≥ threshold? ── yes ─→ answer
                              │ no
                              ▼
          best model  ─────────────────────────────→ answer
```

Matching the accuracy of the best single model, FrugalGPT cut the cost by 59% to 98% on three datasets
(tb-frugalgpt-a-method-to-cut-ai-costs-and-maintain-quality). The scorer is the critical part: a scorer that trusts bad answers saves
money and loses quality. Measure both, and pick the threshold on a validation set.

## 2. Run only part of the model

- **Contextual sparsity (Deja Vu).** For a given input, most attention heads and feed-forward neurons barely matter. Small predictor
  networks look at the input and choose which heads and neurons to run. A 175-billion-parameter OPT generated 128 tokens in 20 ms,
  against 40 ms for an optimized implementation of the full model, with no loss of accuracy
  (tb-deja-vu-a-method-that-boosts-llm-speed-by-activating-only-essential-neural-parts).
- **Mixture of experts (MoE).** A gate sends each token to a few expert feed-forward networks out of many. The model can be huge while
  each token uses a small part. GLaM, with 1.2 trillion parameters, needed 456 MWh to train, against 1,287 MWh for the 175-billion GPT-3,
  and beat GPT-3 on most zero- and one-shot task groups (tb-efficiency-experts). The Switch Transformer routes each token to just **one**
  expert (tb-bigger-faster-transformers). DeepSeek-V3 (week 11) is a modern MoE.

## 3. Make the model smaller

**Pruning** sets weights to zero. Classic **magnitude pruning** drops the smallest weights. But in large language models, a few input
features have activations up to 20 times larger than the rest, so a small weight on such a feature can matter a lot. **Wanda** scores each
weight by $|W_{ij}| \cdot \lVert X_j \rVert_2$: its magnitude times the norm of its input feature over a small calibration set. It
prunes the lowest scores **within each output row**, and it needs no retraining
(tb-researchers-devise-pruning-method-that-boosts-ai-speed).

Pruning single weights gives sparse matrices, which need special hardware or kernels to run faster. **Structured pruning** removes whole
units. Gate Decorator learns a scale for each convolutional filter, ranks filters by their effect on the loss and removes the weakest.
It cut a ResNet's compute by 55% on ImageNet for a 0.67-point accuracy drop (tb-high-accuracy-low-compute).

**Quantization and codebooks** store fewer bits per weight. One method learns a small codebook of weight groups and stores, per group,
only a pointer to its codebook entry. It gave the best ImageNet accuracy for models of 5 MB and 10 MB (tb-honey-i-shrunk-the-network).
The int4 models that run on a 4 GB GPU use the same idea.

## 4. Make attention cheaper

Full attention costs grow with $n^2$ for $n$ tokens. Four answers from the posts:

| Idea | Example | How |
|---|---|---|
| sparse patterns | BigBird | each token attends to a window, a few global tokens and a few random ones: linear cost; 8 times longer inputs in 16 GB |
| kernel trick | linear attention | rewrite softmax attention with a feature map so the sum can be computed once; RNN-like generation, over 400 times faster on one image task |
| forget tokens | Expire-Span | each token learns how long it stays in memory; unimportant tokens are dropped |
| attend locally, then merge | NesT | attention within image blocks, then merge blocks; matched a model with 57% more compute |

A fifth answer is to use attention less: a search over architectures replaced about two thirds of the attention layers of a language
model with feed-forward layers, at the same perplexity and a third less time (tb-selective-attention). Compare Mamba (week 7) and
Delethink (week 11).

## 5. Generate in fewer steps

Generation cost is steps × cost per step:

- A diffusion model removes noise over many steps. Trained against a **discriminator**, like a GAN, a student learns to generate in 1 to
  4 steps instead of 50 (tb-for-faster-diffusion-think-a-gan). **Paella** denoises a small grid of image *tokens* instead of pixels, in
  a few steps (tb-the-paella-model-for-fast-image-generation-explained).
- Speech: **FastSpeech** predicts how long each phoneme lasts, then generates all spectrogram frames in parallel instead of one after
  another: 270 times faster spectrogram generation (tb-text-to-speech-in-parallel).

## Fit the hardware

- **Once-for-all** trains one large network whose subnetworks (fewer layers, filters, smaller kernels) all work. For each device, a
  search picks the best subnetwork, with no new training (tb-build-once-run-anywhere).
- On a Raspberry Pi Pico microcontroller, latency tracked the number of multiply-adds, so a grid search over small CNNs under a compute
  budget found self-driving models that fit (tb-how-to-run-pilotnet-on-a-raspberry-pi-pico-microcontroller).
- Even matrix multiplication can be improved: **AlphaTensor** treated finding a multiplication algorithm as a game and found a way to
  multiply 4 × 4 binary matrices with 47 multiplications, against 49 for Strassen's method
  (tb-alphatensor-for-faster-matrix-multiplication-explained).

## Summary

- Cascade: cheap model first, a scorer decides whether to escalate. Tune the threshold for cost and quality together.
- Contextual sparsity and mixture of experts run only part of the model for each input.
- Wanda prunes by |weight| × input-activation norm per output row; structured pruning removes whole filters and gives real speed-ups.
- Sparse, linear, expiring and local attention cut the $n^2$ cost; some attention layers can be replaced outright.
- Fewer generation steps (distilled diffusion, token denoising, parallel speech) cut the cost of generation.
