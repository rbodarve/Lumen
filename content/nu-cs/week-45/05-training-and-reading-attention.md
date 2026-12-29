---
id: w45-05-training-and-reading-attention
title: Training the attention model and reading its attention
week: 45
order: 5
minutes: 30
objectives:
  - compare the attention model's loss, perplexity and BLEU with notebook 1's model
  - find the best epoch in a training log, and the point where overfitting starts
  - read an attention map and explain how translate_sentence collects it
  - recompute BLEU from its four precisions and the brevity penalty
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/2 - Neural Machine Translation by Jointly Learning to Align and Translate.ipynb (train_fn, evaluate_fn, 10 epochs with clip 1.0 and teacher_forcing_ratio 0.5, training log, tut3-model.pt, test loss 3.242 / PPL 25.572; translate_sentence returning attentions; plot_attention with matshow; test_data[0] 'Ein Mann mit einem orangefarbenen Hut, der etwas anstarrt.'; 'Ein Mann sieht sich einen Film an.'; evaluate.load('bleu') with the spaCy tokenizer: bleu 0.283, precisions, brevity_penalty 1.0, length_ratio 1.02)"}
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/1_Sequence_to_Sequence_Learning_with_Neural_Networks.ipynb (test loss 3.867 / PPL 47.816, bleu 0.131)"}
verified: false
---
# Training the attention model and reading its attention

Notebook 2 trains and evaluates with the same functions as notebook 1: Adam, `CrossEntropyLoss(ignore_index=pad_index)`, gradient clipping at 1.0, teacher forcing 0.5, ten epochs, and the checkpoint with the best validation loss. So the two notebooks give a fair comparison of the two models.

## Reading the training log

| Epoch | Train loss | Valid loss | Valid PPL |
|---|---|---|---|
| 1 | 5.011 | 4.800 | 121.5 |
| 4 | 2.912 | 3.427 | 30.8 |
| 6 | 2.216 | **3.261** | **26.1** |
| 8 | 1.764 | 3.328 | 27.9 |
| 10 | 1.478 | 3.418 | 30.5 |

The training loss falls at every epoch. The validation loss is lowest at epoch 6 and then rises: the model starts to **overfit** after epoch 6. The saved file `tut3-model.pt` therefore holds the epoch-6 weights, and the test uses them. Ten epochs were more than this model needed, but the checkpoint rule makes the extra epochs harmless. They only cost time.

## The comparison

| | Notebook 1 (LSTM, no attention) | Notebook 2 (attention) |
|---|---|---|
| Test loss | 3.867 | 3.242 |
| Test perplexity | 47.8 | 25.6 |
| Test BLEU | 0.131 | 0.283 |

The attention model has a lower perplexity and more than twice the BLEU. Two cautions apply. The models differ in more than attention: notebook 2 also uses a bidirectional encoder, a GRU and a larger `fc_out`. And each number comes from one training run with one seed, so it has some random spread. The gap is large enough that attention is the likely main cause, but these two runs alone cannot prove it.

## Collecting the attention map

`translate_sentence` encodes one sentence, then decodes greedily up to 25 steps. At each step the decoder also returns its attention weights, one per source token. The function stores them in row i of `attentions`, shape [25, 1, source length], and finally keeps one row per produced word. `plot_attention` draws the rows as an image with `matshow`: one row per English word, one column per German token, bright = high weight.

Where German and English keep the same word order, as in "ein mann mit einem orangefarbenen hut", a good model gives a map close to a diagonal. The notebook's saved map for the test sentence does:

- "a", "man" and "with" put most weight on "ein", "mann" and "mit".
- "orange" and "hat" spread their weight over "einem", "orangefarbenen" and "hut".
- "welding" and "something" put their weight on "der" and "etwas". The verb "anstarrt" gets clear weight only at "." and `<eos>`, after the wrong verb is already written.

So the map shows *where* the error happened: when the model chose its verb, it was not looking at the German verb. The map does not prove why; it only shows the weights. Attention is learned without any alignment labels; the map is only a by-product of minimising the translation loss.

## Two translations

1. **The test sentence.** The reference is "A man in an orange hat starring at something." The model writes "a man with an orange hat is welding something." The model's "welding" is wrong, since "anstarrt" means "stares at". The reference has a typo too: "starring" for "staring". Reference translations are written by people and contain errors; BLEU counts against them anyway.
2. **The film sentence.** "Ein Mann sieht sich einen Film an." gives "a man watches a a a ." The decoder repeats "a" and never writes "film". Greedy decoding cannot undo a bad step, and nothing stops the decoder from attending to the same source words again. ("Film" is in the vocabulary only if it occurs at least twice in the training data; if not, its id is `<unk>`.)

## BLEU from its parts

The notebook calls `evaluate.load("bleu")` with the same spaCy tokenizer and gets 0.283. Lesson 3 described BLEU in words; here is the formula. BLEU is the brevity penalty times the geometric mean of the clipped 1- to 4-gram precisions:

BLEU = BP × (p₁ · p₂ · p₃ · p₄)^(1/4)

The notebook's precisions are 0.612, 0.359, 0.216 and 0.135. Their geometric mean is 0.2830, the reported score; this was recomputed. The brevity penalty is 1 when the candidates are at least as long as the references, and exp(1 − r/c) otherwise, where c is the candidate length and r the reference length. The translations total 13,326 tokens against 13,058 in the references (length ratio 1.02), so BP = 1. With a ratio of 0.9, BP would be exp(1 − 1/0.9) = 0.895, a loss of over 10%.

The precisions fall fast with n: most single words are right, but only 14% of the 4-grams match. Tokenisation and lower-casing change BLEU, so scores are comparable only when both are the same.

## Summary

- Validation loss is lowest at epoch 6; the checkpoint keeps those weights.
- Attention nearly halves the perplexity and doubles BLEU against notebook 1, in one run each.
- The attention map is one row of weights per produced word, learned without labels.
- BLEU = BP × geometric mean of p₁ … p₄; BP = 1 when the output is not shorter than the references.
