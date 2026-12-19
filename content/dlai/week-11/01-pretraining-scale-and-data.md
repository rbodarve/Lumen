---
id: w11-01-pretraining-scale-and-data
title: "Pretraining: scale, data and memory"
week: 11
order: 1
minutes: 40
objectives:
  - split a compute budget between model size and training tokens (the Chinchilla rule)
  - explain why filtering for quality has an optimum that moves with compute
  - explain model collapse and why some real data prevents it
  - measure memorization in bits and name one way to reduce it
  - name the main tricks that cut the memory and compute of pretraining
sources:
  - {id: tb-finding-the-best-data-to-parameter-ratio-for-nlp-models, scope: "Whole post (Chinchilla)"}
  - {id: tb-rightsizing-neural-nets, scope: "Whole post"}
  - {id: tb-the-limits-of-pretraining, scope: "Whole post"}
  - {id: tb-scaling-laws-reveal-the-impact-of-data-quality-in-vision-language-model-training, scope: "Whole post"}
  - {id: tb-automated-method-organizes-large-datasets-for-more-representative-training-data, scope: "Whole post"}
  - {id: tb-researchers-find-models-with-more-parameters-copy-more-bits-from-training-sets, scope: "Whole post"}
  - {id: tb-a-technique-that-masks-tokens-in-large-language-models-protecting-data-privacy, scope: "Whole post (goldfish loss)"}
  - {id: tb-study-reveals-serious-defects-in-models-trained-on-their-own-content, scope: "Whole post (model collapse)"}
  - {id: tb-could-training-on-generated-output-doom-ais-future, scope: "Whole post"}
  - {id: tb-galore-a-memory-saving-method-for-pretraining-and-fine-tuning-llms, scope: "Whole post"}
  - {id: tb-researchers-describe-training-methods-and-hardware-choices-for-deepseeks-v3-and-r1-models, scope: "Whole post"}
  - {id: tb-more-reliable-pretraining, scope: "Whole post (VICReg)"}
verified: false
---
# Pretraining: scale, data and memory

Weeks 8 to 10 follow the life of an LLM in the courses: pretraining, fine-tuning, post-training. Week 11 has no course. It is built from
research posts of The Batch, and it asks one question per stage: what does the research say works, and what does it cost? This lesson
covers pretraining: next-token prediction on a huge amount of text (week 7, lesson 3).

## How big a model for my budget?

Training compute is roughly $C \approx 6ND$ floating point operations, where $N$ is the number of parameters and $D$ the number of
training tokens. (Each token costs about 2 operations per parameter forward and 4 backward.) For a fixed $C$, you can train a big
model on few tokens or a small model on many.

DeepMind trained hundreds of models from 70 million to 10 billion parameters with compute budgets of $10^{18}$ to $10^{21}$ operations,
and found the best split for each budget (tb-finding-the-best-data-to-parameter-ratio-for-nlp-models). The result: **scale parameters
and tokens together.** Double the parameters, double the tokens, so four times the compute. This works out to about **20 tokens per
parameter**.

The proof was Chinchilla. Gopher had 280 billion parameters and 300 billion tokens. Chinchilla had the same budget,
$5.76 \times 10^{23}$ operations, but 70 billion parameters and 1.4 trillion tokens. It beat Gopher: 65.1% against 54.4% on
BIG-bench. Check the numbers: $6 \times 70\text{B} \times 1.4\text{T} \approx 5.9 \times 10^{23}$.

Two caveats:

- The rule minimizes **training** compute. A model that will serve millions of requests is cheaper to *run* when it is small, so
  modern small models are trained on far more than 20 tokens per parameter. Llama-style 8B models see trillions of tokens.
- Earlier work fitted one equation for the error as a function of model and data size, for vision and language. After fitting
  task constants on validation data, it predicted test error within 1% on average (tb-rightsizing-neural-nets). Scaling laws make
  large runs plannable from small ones.

A better pretrained model is not always a better fine-tuned one. A meta-analysis of 4,800 image experiments found that fine-tuned
accuracy rises with pretrained accuracy and then **plateaus**; sometimes it even falls (tb-the-limits-of-pretraining).

## Which data?

**Quality has an optimum, and it moves with compute.** CMU trained CLIP models on the top 10%, 30% or 40% of 128 million image-text
pairs, ranked by quality (tb-scaling-laws-reveal-the-impact-of-data-quality-in-vision-language-model-training). Each repeat of an
example is worth a little less than the last. So:

| Examples seen in training | Best subset |
|---|---|
| 32 million | top 10% |
| 128 million | top 30% |
| 640 million | top 40% |

With little compute, show only the best data. With more compute, add slightly worse data rather than repeating the best data again.

**Balance.** Web data is unbalanced: in one clustering of web images, about 300 of 10,000 clusters were "website". Meta balanced
datasets by running k-means again on the cluster centres, several levels deep, then sampling equally from each cluster. A LLaMA-7B
pretrained on the balanced text scored 52.7% on HellaSwag against 51.9% for the raw text
(tb-automated-method-organizes-large-datasets-for-more-representative-training-data).

**Synthetic data and model collapse.** Train a model on data from a model, then the next model on *its* output, and so on. Each
model under-samples rare examples and adds its own errors, so the errors pile up: **model collapse**. OPT language models went from
perplexity 34 to 53 after 9 generations of training only on generated text. With 10% of the original data mixed in each time, the
ninth generation reached 37 (tb-study-reveals-serious-defects-in-models-trained-on-their-own-content). The fear is that the web fills
with generated text. But synthetic data made on purpose, filtered and mixed with real data, is now part of training many top models,
and it is the basis of distillation (tb-could-training-on-generated-output-doom-ais-future). Lesson 2 shows how it is done well.

## What does a model memorize?

The **negative log-likelihood** of a text is the number of bits needed to encode it with the model. If a model needs fewer bits for a
training example than a strong reference model does, the difference is a lower bound on what it memorized. With this measure, GPT-style
models stored at most about **3.5 to 3.6 bits per parameter**. On real text, memorization grew with the data until capacity was full;
then the bits per parameter fell and benchmark scores rose: the model began to **generalize**
(tb-researchers-find-models-with-more-parameters-copy-more-bits-from-training-sets).

Memorized text can leak private or copyrighted data. The **goldfish loss** drops some tokens from the loss. The choice depends on a
hash of the preceding tokens, so a repeated passage is masked the same way every time, and the model never learns it word for word.
Random masking would not work: over many repeats, the model still sees every token
(tb-a-technique-that-masks-tokens-in-large-language-models-protecting-data-privacy).

## Cheaper training

- **GaLore** projects each gradient to low rank and keeps the Adam states in that small space, refreshing the projection from time
  to time. A LLaMA 7B pretrained with 22 GB of memory instead of 46 GB for 8-bit Adam, at nearly the same perplexity (14.65 against
  14.61) (tb-galore-a-memory-saving-method-for-pretraining-and-fine-tuning-llms). LoRA (lesson 2) saves memory too, but works worse
  from random weights.
- **DeepSeek-V3** combined a mixture of experts (each token uses only some of the weights: 250 GFLOPs per token against 2,448 for Llama
  3.1 405B), FP8 arithmetic for the large matrix products, expert routing kept within 4 nodes because links inside a node were four
  times faster, and multi-head latent attention: 70 KB of attention cache per token against 516 KB for Llama 3.1
  (tb-researchers-describe-training-methods-and-hardware-choices-for-deepseeks-v3-and-r1-models).

Pretraining is not only for text. VICReg pretrains image encoders without labels by asking for three things: enough variance across
examples (no collapse to one vector), invariance across two views of one image, and little covariance between features (no
redundancy). A linear classifier on its features reached 73.2% on ImageNet, against 76.5% fully supervised (tb-more-reliable-pretraining).

## Summary

- $C \approx 6ND$. For the lowest training compute, grow parameters and tokens together: about 20 tokens per parameter (Chinchilla).
  Models meant for heavy use are trained on more.
- Quality filtering has an optimum: the more compute, the more of the slightly worse data you should keep.
- Training only on model output causes model collapse. Mixing in real data limits it.
- GPT-style models memorize at most about 3.6 bits per parameter; the goldfish loss stops verbatim memorization.
- Low-rank optimizer states, mixture of experts, FP8 and smaller attention caches cut the cost of pretraining.
