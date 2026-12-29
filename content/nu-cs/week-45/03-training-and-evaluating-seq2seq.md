---
id: w45-03-training-and-evaluating-seq2seq
title: Training and evaluating the seq2seq model
week: 45
order: 3
minutes: 30
objectives:
  - line up the outputs and targets for the loss and ignore the padding
  - convert a cross-entropy loss into perplexity and judge it against a uniform guess
  - explain why the notebook keeps the checkpoint with the best validation loss, and how a validation set can be overfitted
  - compute clipped n-gram precision, the core of BLEU, and find two gaps between the notebook and the paper
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/1_Sequence_to_Sequence_Learning_with_Neural_Networks.ipynb (Adam, CrossEntropyLoss(ignore_index=pad_index), train_fn with output[1:] and clip_grad_norm_, evaluate_fn without teacher forcing, 10 epochs, best state_dict, perplexity, overfitting the validation set, BLEU, translate_sentence with max_output_length=25, 'Ein Mann sitzt auf einer Bank.')"}
verified: false
---
# Training and evaluating the seq2seq model

## The loss, lined up

The decoder's first prediction answers `<sos>`, so `outputs[0]` is empty. The training function drops row 0 of both tensors and flattens them:

```text
trg     = [<sos>, y1, y2, y3, <eos>]   ──[1:]──▶ [y1, y2, y3, <eos>]
outputs = [0,     ŷ1, ŷ2, ŷ3, ŷ4]     ──[1:]──▶ [ŷ1, ŷ2, ŷ3, ŷ4]
```

`nn.CrossEntropyLoss(ignore_index=pad_index)` takes raw scores, applies the log-softmax itself, and averages over the tokens whose target is not `<pad>`. Padding never adds to the loss. After `loss.backward()`, `clip_grad_norm_(model.parameters(), 1.0)` limits the gradient norm, as in week 44.

## Perplexity

The notebook prints **perplexity**, exp(loss). A perplexity of k means the model is, on average, as unsure as if it picked uniformly among k words. A loss of 3.0 is a perplexity of about 20. A model that guesses uniformly over 5,893 English words has loss ln 5,893 ≈ 8.68 and perplexity 5,893. So perplexity has a clear scale: from 1 (always right with full confidence) up to the vocabulary size for a blind guess.

The epoch loss is the mean of the per-batch means. Batches differ in their number of real tokens, so this differs slightly from the true mean per token. For comparing epochs, the difference does not matter.

## Choosing the checkpoint

After each epoch, the model is scored on the validation set without teacher forcing. If the validation loss is the best so far, the weights are saved; the test uses those weights. This is early stopping by checkpoint, as in week 42.

The notebook warns that the validation set can be overfitted too. Every change of hyperparameters that is kept because it improved the validation score uses up some of that set's independence. The test set must be used once, at the end.

## BLEU

Translation papers report **BLEU**, not loss. BLEU compares the model's translation with a reference translation by counting shared n-grams, usually for n = 1 to 4. Its core is **clipped n-gram precision**: the share of the candidate's n-grams that also occur in the reference, where each n-gram counts at most as often as in the reference. Clipping stops a candidate such as "the the the the" from scoring well. BLEU combines the four precisions by a geometric mean and multiplies by a brevity penalty for short candidates.

## What the saved run shows

- **Still improving.** After 10 epochs, the training perplexity is 21.6 and the validation perplexity 46.5. The validation loss fell at every epoch, so the saved checkpoint is the last one, and more epochs would likely help.
- **Test.** Loss 3.867, perplexity 47.8, close to the validation value.
- **BLEU.** The clipped precisions for n = 1 to 4 are 0.476, 0.185, 0.086 and 0.042. Their geometric mean is 0.134. The brevity penalty is 0.982, because the translations have 12,830 tokens against 13,058 in the references. So BLEU = 0.134 × 0.982 = 0.131. The notebook's text then says "a BLEU score of 0.14"; its own output is 0.131.
- **First test sentence.** "Ein Mann mit einem orangefarbenen Hut, der etwas anstarrt." becomes "a man in a black shirt is working to his . .": the man is right, the clothing and its colour are wrong, and the full stop repeats.

## Translating a sentence

`translate_sentence` tokenizes the German sentence, encodes it, then feeds the decoder its own best guess (greedy decoding) until it outputs `<eos>` or reaches 25 tokens.

## Three gaps

1. **The bench sentence.** The text says the next input is the German for "A man is watching a film." The sentence is "Ein Mann sitzt auf einer Bank.", which means "A man is sitting on a bench."
2. **The reversed source.** The paper's best-known trick was to feed the source sentence in reverse order. The first source words then sit close to the first target words, which shortens the path the gradient must travel. The paper reports a clear gain from it. The notebook never reverses the source and never mentions the trick.
3. **torchtext.** The notebook needs torchtext, which has had no release since 0.18 in 2024 and does not install with current PyTorch. To run it today, replace the vocabulary with a dictionary, as in lesson 1.

## Summary

- Drop step 0, flatten, and set `ignore_index` to the padding index.
- Perplexity = exp(loss); a uniform guess has perplexity equal to the vocabulary size.
- Keep the checkpoint with the best validation loss; use the test set once.
- BLEU is built on clipped n-gram precision with a brevity penalty.
