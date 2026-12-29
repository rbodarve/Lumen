---
id: w43-06-sentiment-and-next-word-notebooks
title: The sentiment and next-word notebooks
week: 43
order: 6
minutes: 35
objectives:
  - count the parameters of the Flatten and the GlobalAveragePooling1D sentiment models
  - explain how padding enters both models, and why averaging ignores word order
  - build next-word training pairs from a line of text
  - find the two errors that stop the next-word notebook from running
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/04_embeddings_and_sentiment.ipynb (Amazon and Yelp reviews, 80/20 split by position, vocab 1000, embedding 16, max length 100, post padding and truncation, Embedding + Flatten + Dense(6) + Dense(1), projector files, ten invented reviews)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/05_tweaking_the_model.ipynb (vocab 500, max length 50, GlobalAveragePooling1D, 30 epochs, accuracy and loss plots)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/06_predicting_next_word.ipynb (song lyrics corpus, n-gram prefixes, pre padding, to_categorical, Embedding(64) + Bidirectional(LSTM(20)) + softmax, 500 epochs, plot_graphs 'acc', 100-word generation loop)"}
verified: false
---
# The sentiment and next-word notebooks

Notebooks 04 and 05 classify short reviews as positive (1) or negative (0). Notebook 06 trains an LSTM to predict the next word of a song. The review CSV is not on this machine, so this lesson checks the code and counts; the parameter counts were confirmed with Keras.

## Two sentiment models

```text
04: tokens (100) ──Embedding 1000×16──▶ 100×16 ──Flatten──▶ 1600 ──Dense(6)──▶ Dense(1, sigmoid)
05: tokens (50)  ──Embedding 500×16───▶ 50×16 ──GlobalAveragePooling1D──▶ 16 ──Dense(6)──▶ Dense(1, sigmoid)
```

| | Notebook 04 (Flatten) | Notebook 05 (average) |
|---|---|---|
| Embedding | 1000 × 16 = 16,000 | 500 × 16 = 8,000 |
| Dense(6) | 1600 × 6 + 6 = 9,606 | 16 × 6 + 6 = 102 |
| Dense(1) | 7 | 7 |
| Total | 25,613 | 8,109 |

An **embedding** is a lookup table: row k is a learned vector for word number k. With `Flatten`, the Dense layer has separate weights for every position, so "great" as word 3 and "great" as word 30 are unrelated inputs. Averaging uses one 16-number summary for the whole review, wherever each word sits.

## Padding is not ignored

Neither model passes `mask_zero=True` to `Embedding`. The padding token 0 therefore has its own learned vector, and the model reads it like a word. With `GlobalAveragePooling1D`, a review of 5 words in 50 positions is an average of 5 word vectors and 45 copies of the padding vector. The real words get only 10% of the weight, and the padding vector itself carries information about review length. With `mask_zero=True`, the average covers only the real words.

## Order is lost

An average does not change when the words are shuffled. "not good, bad" and "not bad, good" give the same input. The notebook suggests adding "not" to a good review to see what happens. With averaging, "not" can only push the whole review in one direction; it cannot flip the word after it. This is the reason for sequence models such as the LSTM.

## Two things to check in the data handling

1. **The split is by position.** The first 80% of rows train, the last 20% test, with no shuffling. If the file is ordered, for example Amazon reviews first and Yelp reviews last, the test set comes from a different source. Look at `dataset.head()` and `dataset.tail()`, or shuffle with a fixed seed first.
2. **The tokenizer is fitted on the training sentences only.** That is correct. Test words it has not seen become OOV, as they would in use.

## What the saved runs show

The notebooks keep their outputs from one run, so you can read the results without the CSV.

**Notebook 04 learned nothing.** From epoch 3 on, training accuracy stays at 0.5229 and validation accuracy at 0.4110. All ten invented reviews get the same score, 0.51732725. The output no longer depends on the input, so the model calls every review positive. Its accuracies are therefore the share of positive labels: 52% in the training rows and 41% in the test rows. Those two shares differ, which is direct evidence that the split by position (item 1 above) gives a test set unlike the training set.

**Notebook 05 learned, then overfitted.** After 30 epochs, training accuracy is 0.908 and validation accuracy 0.742. Over epochs 26 to 30, the training loss falls from 0.26 to 0.24, while the validation loss rises from 0.49 to 0.51. "Everything was cold" and "Everything was green" get the same score to 8 digits, 0.63538325. So their padded inputs must be identical: "cold" and "green" both fell outside the 500-word vocabulary and became OOV.

## Next-word training pairs

Notebook 06 turns each line into all its prefixes. A line with token numbers [5, 9, 2, 7] gives three examples:

```text
[5, 9]        → input [5],       label 9
[5, 9, 2]     → input [5, 9],    label 2
[5, 9, 2, 7]  → input [5, 9, 2], label 7
```

All prefixes are pre-padded to the longest one; then the last column is the label and the rest is the input. Pre-padding keeps the real words next to the label. `to_categorical` turns each label into a one-hot vector of length `total_words`, which includes index 0. The model is `Embedding(64)`, then `Bidirectional(LSTM(20))` with 13,600 parameters, then a softmax over all words.

## The notebook does not run to the end

1. `plot_graphs(history, 'acc')` raises a KeyError. With `metrics=['accuracy']`, Keras stores the history under `'accuracy'`.
2. `np.argmax(model.predict(token_list), verbose=0)` raises `TypeError: argmax() got an unexpected keyword argument 'verbose'`. The argument belongs to `predict`: `np.argmax(model.predict(token_list, verbose=0))`.

Three smaller points:

- The seed text "Laurence went to dublin" starts with a word that is not in the song. The tokenizer has no OOV token, so "laurence" is dropped silently.
- The inner loop searches the whole word index for every new word. `tokenizer.index_word[predicted]` is a direct lookup.
- 500 epochs on one song, with no validation data, measure memorisation. Picking the most likely word every time (greedy decoding) also tends to repeat phrases in loops.

## Summary

- Flatten gives position-specific weights; averaging gives one order-free summary.
- Without `mask_zero=True`, padding is read as a word and dilutes the average.
- Next-word data: every prefix of a line, pre-padded, last token as the label.
- Fix `'acc'` to `'accuracy'` and move `verbose=0` into `predict`.
