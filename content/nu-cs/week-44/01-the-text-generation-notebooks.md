---
id: w44-01-the-text-generation-notebooks
title: The two text generation notebooks
week: 44
order: 1
minutes: 35
objectives:
  - explain how the generation loop keeps a fixed window of recent words
  - count both models' parameters as a function of the vocabulary size
  - fix the three calls that fail in current Keras
  - replace greedy decoding with temperature sampling
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/07_generating_text.ipynb (Irish lyrics file, n-gram prefixes, Embedding(100) + Bidirectional(LSTM(150)) + softmax, Adam(lr=0.01), commented EarlyStopping, 100 epochs, plot_graphs 'acc', predict_classes, 100 generated words)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/Text_Generation_using_LSTM.ipynb (cinderella.txt, Embedding(70), Bidirectional(LSTM(512, return_sequences=True)), Dropout(0.35), LSTM(256), Dense(128) with L1L2, softmax, 100 epochs, accuracy and loss plots, argmax generation)"}
verified: false
---
# The two text generation notebooks

Both notebooks reuse the data preparation of the next-word notebook from week 43: every prefix of every line, pre-padded, with the last word as the label. Notebook 07 trains on a file of Irish song lyrics. The second notebook trains on a Cinderella story. Neither text file is on this machine, so this lesson checks the code; the API claims and parameter counts were confirmed with Keras 3.13.

## The generation loop

```text
seed text ──texts_to_sequences──▶ tokens ──pad_sequences(maxlen = L − 1)──▶ model ──▶ word probabilities
    ▲                                                                                     │
    └──────────────────────── append the chosen word ◀──── pick a word ◀──────────────────┘
```

L is the longest training prefix. `pad_sequences` truncates at the start by default, so once the text is longer than L − 1 words, the model sees only the most recent L − 1 words. That is a sliding window, and it matches training, where no input was longer than L − 1.

## Parameter counts

Let V be the vocabulary size, `len(word_index) + 1`.

| Model | Layers | Parameters |
|---|---|---|
| 07 | Embedding(V, 100), Bidirectional(LSTM(150)), Dense(V) | 100V + 301,200 + 301V = 401V + 301,200 |
| Cinderella | Embedding(V, 70), Bi-LSTM(512) sequences, LSTM(256), Dense(128), Dense(V) | 70V + 2,387,968 + 1,311,744 + 32,896 + 129V = 199V + 3,732,608 |

The bidirectional LSTM in notebook 07 outputs 2 × 150 = 300 values, so the output layer has 301 weights per word, bias included. The Cinderella model has over 3.7 million parameters before the vocabulary is counted. One short story has far fewer words than that, and neither notebook keeps validation data. The training accuracy measures how well the model memorises the text.

`Dense(128)` in the Cinderella model has no activation. It is a linear layer followed by the linear part of the softmax layer. Together they act as one linear map limited to rank 128. That is a bottleneck that saves parameters, but it adds no non-linearity.

## Three calls that fail in current Keras

1. **`Adam(lr=0.01)`** raises `ValueError: Argument(s) not recognized: {'lr': 0.01}`. The argument is `learning_rate`.
2. **`model.predict_classes`** no longer exists. Use `np.argmax(model.predict(token_list, verbose=0), axis=-1)`.
3. **`plot_graphs(history, 'acc')`** raises a KeyError, as in week 43: the key is `'accuracy'`.

Smaller points: `print(model)` prints the object's address, not the summary, which is commented out. `print(model.summary())` in the second notebook prints the summary and then `None`, because `summary()` returns nothing. Its saved summary also lists every layer as "0 (unbuilt)" with 0 parameters in total: the model has no `Input`, so Keras 3 builds the layers only at the first `fit`. The commented `EarlyStopping` watches `val_loss`, but `fit` gets no validation data, so it could not work if uncommented.

## What the saved runs show

Both notebooks keep the outputs of one run.

- **Notebook 07 (2019, old Keras).** V = 2,690 and there are 12,038 training prefixes, each 15 words long after padding. The model therefore has 401 × 2,690 + 301,200 = 1,379,890 parameters, over 100 per training example. The log key is `'acc'`, which old Keras used; that is why `plot_graphs(history, 'acc')` worked then. After 100 epochs at learning rate 0.01, training accuracy is 0.72, and the loss jumps between 1.09 and 1.21 over the last five epochs.
- **Cinderella (2025, Keras 3).** The text file has 14,025 bytes. Each epoch runs 77 batches of 32, so there are about 2,450 training prefixes for more than 3.7 million parameters. Training accuracy reaches about 0.96 and then falls to 0.87 in the last epochs, while the loss rises from 0.19 to 0.49. Without validation data and a checkpoint, the run keeps the final, worse weights.

Neither 100-word sample loops, but the Cinderella text stutters: "tears tears", "whose whose".

## Greedy decoding and its fix

Both loops take the most likely word every time (greedy decoding). The model is deterministic, so the same window always gives the same next word. Once a window repeats, the text loops forever.

**Temperature sampling** picks the next word at random from the predicted probabilities, sharpened or flattened first:

```text
p_i ∝ exp(log p_i / T)
```

T = 1 samples from the model's own probabilities. T < 1 favours likely words; as T → 0 it becomes greedy. T > 1 flattens the distribution and gives more surprising, less coherent text.

## Summary

- Default pre-truncation turns the generation loop into a sliding window of L − 1 words.
- The embedding and output layers grow with the vocabulary: 401 and 199 parameters per word.
- Use `learning_rate=`, `np.argmax(model.predict(...))` and the `'accuracy'` key.
- Greedy decoding loops; temperature sampling trades coherence for variety.
