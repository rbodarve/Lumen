---
id: w45-01-preparing-translation-data
title: Preparing translation data for seq2seq
week: 45
order: 1
minutes: 30
objectives:
  - follow the notebook's pipeline from sentence pairs to padded batches
  - build a vocabulary with a minimum frequency, special tokens and a default unknown index
  - explain why rare training words must become <unk> and why the vocabulary comes from the training set only
  - pad a batch in PyTorch's time-major layout
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/1_Sequence_to_Sequence_Learning_with_Neural_Networks.ipynb (introduction, Multi30k German-English, spaCy tokenizers, tokenize_example with lowercasing and <sos>/<eos>, build_vocab_from_iterator with min_freq=2 and specials, set_default_index, numericalize_example, with_format('torch'), collate_fn closure with pad_sequence, DataLoader with batch size 128)"}
verified: false
---
# Preparing translation data for seq2seq

This week's first notebook is a PyTorch tutorial by Ben Trevett. It rebuilds the model from Sutskever, Vinyals and Le's 2014 paper "Sequence to Sequence Learning with Neural Networks", and translates German into English. Its data is Multi30k: about 30,000 image captions, each in English and German. This lesson covers the data preparation; the next two cover the model and its training.

```text
("ein mann …", "a man …") ──spaCy tokenizer──▶ tokens ──lowercase, add <sos> … <eos>──▶
  ──vocabulary lookup──▶ ids ──pad_sequence──▶ tensor [length, batch] ──▶ model
```

## Tokens and special tokens

spaCy splits each sentence into tokens, so "good morning!" becomes `good`, `morning`, `!`. Unlike week 43's Keras `Tokenizer`, it keeps punctuation as tokens. The notebook lowercases every token and wraps each sentence in `<sos>` (start of sequence) and `<eos>` (end of sequence). The decoder needs `<sos>` as its first input and must learn to output `<eos>` to stop.

The vocabulary adds four special tokens first, so they get the same indices in both languages:

| Index | Token | Use |
|---|---|---|
| 0 | `<unk>` | any word not in the vocabulary |
| 1 | `<pad>` | padding |
| 2 | `<sos>` | start of a sentence |
| 3 | `<eos>` | end of a sentence |

## Why min_freq = 2

Only tokens that appear at least twice in the training set enter the vocabulary. All others become `<unk>`. The notebook explains the reason: the test set will contain words the model has never seen. If the training set never contained `<unk>`, the model would never learn what to do with it. Mapping rare training words to `<unk>` gives it practice.

The vocabulary is built from the training set only. Words that occur only in the validation or test set must look unknown to the model, as they would in real use. Using them would leak information and inflate the scores.

## A torchtext quirk

torchtext's vocabulary does not return `<unk>` for a missing word by default; it raises an error. The notebook calls `set_default_index(unk_index)` to fix this. Two more points about torchtext:

- Development stopped in 2024; version 0.18 was its last release. It does not install alongside current PyTorch versions, such as the 2.14 used in this course. A plain Python dictionary with `dict.get(token, unk_index)` does the same job, as the exercise shows.
- Once a word becomes `<unk>`, the original word is lost. The notebook demonstrates this with "crime".

## Batches in time-major layout

`nn.utils.rnn.pad_sequence` pads a list of id tensors with `<pad>` (index 1) to the longest one. By default it returns shape [length, batch]: one **column** per sentence, which is the layout `nn.LSTM` expects by default. Keras's `pad_sequences` returned one row per sentence.

```text
sentences [2, 5, 3] and [2, 7, 8, 9, 3]  ──pad_sequence──▶  [[2, 2],
                                                              [5, 7],
                                                              [3, 8],
                                                              [1, 9],
                                                              [1, 3]]
```

The padding goes at the end. The loss later ignores it with `ignore_index=pad_index`.

## Summary

- spaCy keeps punctuation as tokens; every sentence gets `<sos>` and `<eos>`.
- Special tokens come first: `<unk>` 0, `<pad>` 1, `<sos>` 2, `<eos>` 3.
- min_freq = 2 puts `<unk>` into the training data, so the model learns to handle it.
- Build the vocabulary from training data only.
- `pad_sequence` returns [length, batch] by default.
