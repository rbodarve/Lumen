---
id: w46-03-training-and-decoding-the-transformer
title: Training and decoding the Transformer
week: 46
order: 3
minutes: 30
objectives:
  - split a target into decoder input and expected output, and explain why one forward pass trains every position
  - compute the warm-up learning-rate schedule and its peak
  - mask the loss for padding, and find where the notebook's accuracy still counts padding
  - trace greedy decoding and name its two costs in the notebook
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/transformer-from-scratch.ipynb (ted_hrlr_translate/pt_to_en via TFDS, SubwordTextEncoder target_vocab_size 2**13, start/end ids vocab_size and vocab_size+1, MAX_LENGTH 40 filter; CustomSchedule lrate = d_model^-0.5 · min(step^-0.5, step · warmup^-1.5), warmup 4000, Adam beta_2 0.98 epsilon 1e-9; loss_function with padding mask; SparseCategoricalAccuracy; tar_inp / tar_real, 'SOS A lion in the jungle is sleeping EOS'; train_step with tf.function input_signature; 20 epochs, checkpoint every 5; evaluate: greedy loop up to MAX_LENGTH calling transformer on the whole output each step; translate examples; beam search suggestion; !pip install tfds-nightly, matplotlib==3.2.2 pin)"}
verified: false
---
# Training and decoding the Transformer

The notebook trains the model on about 50,000 Portuguese-English sentence pairs from TED talk transcripts, using TensorFlow Datasets. Sentence pairs longer than 40 subword tokens are dropped. Each language gets a subword tokenizer with a target size of 2¹³ = 8,192 pieces. The start and end tokens get the two ids just past the vocabulary, `vocab_size` and `vocab_size + 1`.

## One pass trains every position

The target "SOS A lion in the jungle is sleeping EOS" is split in two:

```text
tar_inp  = SOS  A     lion  in   the     jungle  is        sleeping      (decoder input)
tar_real = A    lion  in    the  jungle  is      sleeping  EOS           (expected output)
```

The decoder reads all of `tar_inp` at once. The look-ahead mask from lesson 1 lets position t see only positions 0 … t, so its prediction of `tar_real[t]` cannot peek at the answer. One forward pass therefore trains all eight predictions in parallel. Weeks 44 and 45's RNN decoder needed eight sequential steps. This is teacher forcing for every position, with no `teacher_forcing_ratio`: the true previous words are always fed.

## The warm-up schedule

The learning rate follows the paper's formula, with warmup = 4,000 steps:

lrate = d_model^(−0.5) · min(step^(−0.5), step · warmup^(−1.5))

For the first 4,000 steps the second term is smaller, so the rate rises linearly. After that the first term is smaller, and the rate decays as 1/√step. The peak is at step 4,000: 128^(−0.5) · 4,000^(−0.5) ≈ 0.0014 for d_model = 128. At step 1 it is 3.5 × 10⁻⁷, and at step 40,000 it is 0.00044. A larger model gets a smaller rate: d_model = 512 peaks at 0.0007. The warm-up protects the post-LN layers of lesson 2, whose early gradients are large and unstable. Adam uses β₂ = 0.98 and ε = 10⁻⁹, as in the paper.

## Loss and accuracy

`loss_function` computes the cross-entropy at every position, multiplies by a mask that is 0 where the target is the padding id 0, and divides by the number of real tokens. This is the same masked mean as week 45's `ignore_index`.

The accuracy metric is not masked. `train_accuracy(tar_real, predictions)` counts every position, padding included. The loss never trains the model on pad positions, so its guesses there are arbitrary, and the printed accuracy is distorted by how much padding each batch holds. Pass the same mask as `sample_weight`, or compute the accuracy only where the target is not 0.

## What the saved run shows

The notebook trained for 20 epochs, about 52 seconds each on a Colab GPU. The loss fell from 7.11 in epoch 1 to 1.17 in epoch 20. The printed accuracy rose only from 0.05 to 0.34. Padding explains part of this. The pad id 0 is never a training target, and the softmax loss pushes its score down at every position, so the model almost never predicts 0. Every pad position then counts as wrong. The printed accuracy is about the accuracy on real tokens times the share of real tokens in the batch. The notebook does not print a masked accuracy, so its true value is unknown.

The saved translations are close to the references. "os meus vizinhos ouviram sobre esta ideia." becomes "my neighbors heard about this idea .", which reads better than the reference "and my neighboring homes heard about this idea .". A word-overlap score such as BLEU would still mark the model down.

## Greedy decoding

`evaluate` translates one sentence:

1. Encode the Portuguese sentence with start and end ids.
2. Start the output with the English start id.
3. Run the whole Transformer on (input, output so far) and take the argmax at the **last** position.
4. Stop if it is the end id; otherwise append it and repeat, up to 40 times.

This has two costs. First, step 3 runs the encoder again at every step, although its output never changes; computing it once before the loop gives the same result. Second, the decoder recomputes every earlier position at every step, so a sentence of n tokens costs about n²/2 position computations. Libraries avoid this with a key-value cache, which stores each layer's keys and values for the earlier positions. Greedy decoding also cannot undo a bad word; the notebook suggests beam search.

## Running it in 2026

The notebook needs `tfds-nightly`, pins `matplotlib==3.2.2` to dodge a plotting bug, and builds tokenizers with `tfds.deprecated.text.SubwordTextEncoder`, which is marked as deprecated. TensorFlow has since rewritten the tutorial. To study the ideas, the same model fits in PyTorch with `nn.TransformerEncoderLayer` and `nn.TransformerDecoderLayer` (lesson 2's counts match them). Check the mask convention of each API first (lesson 1).

## Summary

- tar_inp drops the last token, tar_real drops the first; the look-ahead mask lets one pass train every position.
- Learning rate: linear warm-up to step 4,000, then 1/√step decay; peak ≈ 0.0014 at d_model = 128.
- The loss is masked for padding; the notebook's accuracy is not.
- Greedy decoding in the notebook re-runs the encoder and all earlier positions at every step.
