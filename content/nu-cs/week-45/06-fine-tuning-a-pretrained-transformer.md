---
id: w45-06-fine-tuning-a-pretrained-transformer
title: Fine-tuning a pretrained Transformer
week: 45
order: 6
minutes: 30
objectives:
  - explain what fine-tuning a pretrained BERT encoder with a new classification head means
  - trace the notebook's Hugging Face pipeline from dataset to Trainer
  - compute the number of training steps the Trainer will run
  - find four costs or faults in the notebook and fix them
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/3 - Transformers.ipynb (!pip install datasets; load_dataset('yelp_review_full') with 650,000 train and 50,000 test reviews; AutoTokenizer bert-base-cased; padding='max_length', truncation=True; dataset.map batched; shuffle(seed=42).select(range(1000)); AutoModelForSequenceClassification num_labels=5 and the newly initialised classifier warning; TrainingArguments(output_dir='test_trainer') twice, evaluation_strategy='epoch'; evaluate accuracy; compute_metrics with argmax; Trainer; trainer.train() at 0/375; AdamW FutureWarning; model.safetensors 436 MB)"}
verified: false
---
# Fine-tuning a pretrained Transformer

The notebook's title is "Transformers", but it does not build a Transformer. It uses the Hugging Face **transformers** library to fine-tune a pretrained model for review classification. The Transformer architecture itself comes in week 46. This lesson explains the idea of fine-tuning and checks the notebook's steps.

## The idea

**BERT** (Devlin et al., 2018) is a Transformer encoder, pretrained on a large text corpus to predict masked words. It reads a whole text and gives a vector for every token, plus one for a special first token, `[CLS]`. `bert-base-cased` has about 110 million parameters and keeps upper and lower case apart.

**Fine-tuning** reuses those pretrained weights for a new task. `AutoModelForSequenceClassification.from_pretrained("bert-base-cased", num_labels=5)` loads the encoder and adds a new `Linear(768, 5)` head on top of the `[CLS]` vector. The library warns that `classifier.weight` and `classifier.bias` are "newly initialized": these 768 × 5 + 5 = 3,845 parameters are random, and training must set them. All other weights start from pretraining and are also updated, but only a little. This is the transfer learning of week 43, applied to text.

## The pipeline

```text
load_dataset("yelp_review_full")      650,000 train / 50,000 test reviews, labels 0-4 (1-5 stars)
        │
AutoTokenizer("bert-base-cased")      text ─▶ token ids, padded or cut to 512
        │
dataset.map(..., batched=True)        tokenize every review
        │
shuffle(seed=42).select(range(1000))  1,000 train + 1,000 eval reviews
        │
Trainer(model, args, datasets, compute_metrics) ─▶ trainer.train()
```

The tokenizer must be the one the model was pretrained with: the ids index the model's embedding table. `compute_metrics` receives the logits and the labels, takes `argmax` over the five classes and returns the accuracy. With five balanced classes, guessing gives 20%.

## How many steps?

The notebook sets only `output_dir` and `evaluation_strategy`, so the other settings keep their defaults: batch size 8, 3 epochs, learning rate 5 × 10⁻⁵ with AdamW and a linear decay. One epoch over 1,000 reviews is ⌈1,000 / 8⌉ = 125 steps, so training runs 3 × 125 = 375 steps. The progress bar in the notebook shows 0/375, which agrees. The saved output stops there, so the notebook never shows its accuracy.

## Four costs and faults

1. **Tokenizing 700,000 reviews to use 2,000.** The notebook maps the tokenizer over both full splits and only then selects 1,000 reviews from each. Selecting first and tokenizing second gives the same 2,000 examples, about 350 times faster.
2. **Padding every review to 512.** `padding="max_length"` pads each review to the model's maximum of 512 tokens. Attention is computed over every position, so short reviews pay the full cost of 512. Tokenize with `truncation=True` only, and let `DataCollatorWithPadding(tokenizer)` pad each batch to its own longest review. This is **dynamic padding**.
3. **Old names.** Newer versions of transformers renamed `evaluation_strategy` to `eval_strategy` and dropped the old name. The FutureWarning about AdamW comes from the library's own old optimizer; current versions use `torch.optim.AdamW`. The first `TrainingArguments(output_dir="test_trainer")` cell is dead: a later cell replaces it.
4. **Not offline.** `!pip install datasets` is a notebook shell command, not Python. The first run also downloads the dataset (196 MB) and the model weights (436 MB). After that they come from the local cache.

A model of this size fine-tunes slowly on a CPU. On a small GPU, a shorter `max_length` or a smaller batch may be needed to fit in memory.

## Summary

- Fine-tuning starts from pretrained weights and adds a new, random head for the task.
- The tokenizer must match the pretrained model.
- Trainer steps = epochs × ⌈examples / batch size⌉: 3 × 125 = 375 here.
- Select the subset before tokenizing, and pad per batch, not to 512.
