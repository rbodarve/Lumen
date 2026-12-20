---
id: w30-03-multi-label-metrics-and-the-82-percent
title: "Multi-label metrics: when 88% binary accuracy is below the empty guess"
week: 30
order: 3
minutes: 45
objectives:
  - compute Hamming loss, subset accuracy and micro F1 for a multi-label prediction
  - work out the score of predicting no genre at all and use it as a baseline
  - explain why softmax outputs do not fit multi-label genres and sigmoid outputs do
  - check a paper's split sizes and train, validation and test scores against each other
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/29615_movie_genre_classification_from_rgb_movie_poster_image_using_deep_feed_forward_network (abstract, introduction, model architecture, data augmentation and training settings, experiments and results tables)"}
  - {id: nu-ccadmacl, scope: "Paper/References/manuscript+Timothy+Rainier+Andika (literature review: the multilayered CNN result with accuracy 91.15%, F1 0.22, Hamming loss 0.1 and zero-one loss 0.75)"}
verified: false
---
# Multi-label metrics: when 88% binary accuracy is below the empty guess

The paper's literature review cites studies that classify movie genres from posters. Two of them report numbers that look strong and are not. A poster usually carries two or three genres out of twenty or more, so genre classification is multi-label: each poster gets a set of labels, not one. Accuracy, the metric everyone reaches for, behaves very differently in that setting. This lesson builds the right metrics and then reads the two papers with them.

## Four ways to score a multi-label prediction

Write the true labels as a 0/1 matrix Y, one row per poster and one column per genre, and the prediction as a 0/1 matrix P of the same shape.

| Metric | Definition | Perfect |
|---|---|---|
| Hamming loss | share of all cells where P differs from Y | 0 |
| Binary (label-wise) accuracy | share of all cells where P equals Y, so 1 − Hamming loss | 1 |
| Subset accuracy | share of rows where the whole predicted set is exactly right; 1 − zero-one loss | 1 |
| Micro F1 | F1 over all cells pooled: 2TP / (2TP + FP + FN) | 1 |

Binary accuracy and Hamming loss count every cell, including the many cells where both Y and P are 0. With 28 genres and about 2.5 labels per poster, roughly 91% of cells are 0. Micro F1 ignores true negatives, so it measures what matters: how many of the real genres the model found and how many it invented.

## The empty guess

Predict no genre for every poster. Then every 0 cell is right and every 1 cell is wrong. With 28 genres and k labels per poster, binary accuracy is 1 − k/28: 0.929 for two genres and 0.893 for three. Hamming loss is k/28. Micro F1 is 0, because there are no true positives.

The baseline depends on label density, so always compute it from the data.

## Paper 1: a "deep feed-forward network" on 36,423 posters

The first reference trains InceptionV3, a convolutional network (despite "feed-forward" in the title), on 36,423 IMDb posters with 28 genres, and reports the top three genres per poster. Its results table:

| Split | Accuracy | Binary accuracy | Hamming loss |
|---|---|---|---|
| Training | 33.50% | 0.875 | 0.125 |
| Validation | 36.73% | 0.865 | 0.122 |
| Testing | 82.5% | 0.878 | 0.126 |

Read it with the baseline. A binary accuracy of 0.865 to 0.878 is about what the empty guess scores with three genres per poster, and below it with two. The paper does not report label density or F1, so a reader cannot tell whether the model beats predicting nothing.

Then compare the rows. Test accuracy of 82.5% against 33.5% on training and 36.7% on validation is not plausible for a model that saw only the training data. A test score far above the training score usually means the test set was different in kind (much smaller, easier, or overlapping with training), or the "accuracy" was computed differently. In a sound pipeline, Hamming loss and binary accuracy sum to exactly 1; the validation row gives 0.987 and the test row 1.004, another sign that the rows were not produced the same way.

The split adds to this. The text says 70% training, 20% validation and 10% test. The counts are 25,495, 9,834 and 1,093: 70%, 27% and 3%. A test set of 1,093 posters with 28 labels is small for rare genres. The counts also sum to 36,422, one short of the stated total.

Two settings are inconsistent with multi-label output:

- **Softmax with binary cross-entropy.** The paper says the output layer uses softmax and the loss is binary cross-entropy. Softmax forces the genre probabilities to sum to 1, so two genres cannot both be likely. Multi-label output needs one sigmoid per genre, each an independent yes/no probability, which is what binary cross-entropy expects.
- **Two learning rates and two epoch counts.** The text gives a learning rate of 0.01 in one place and 0.001 in another, and training for 1,000 epochs in one place and 40 in another, next to early stopping with patience 10. A reader cannot rerun this.

## Paper 2: 91% accuracy, F1 0.22

The second reference's literature review cites a multilayered CNN on 7,254 IMDb posters with accuracy 91.15%, precision 0.67, F1 0.22, Hamming loss 0.1 and zero-one loss 0.75. The numbers fit together once you know the definitions. The "accuracy" is binary accuracy, 1 − Hamming loss ≈ 0.9. The zero-one loss of 0.75 means only one poster in four gets its exact genre set. An F1 of 0.22 with precision 0.67 implies a recall of about 0.13 (from F1 = 2PR/(P + R)): the model is right when it names a genre, but it names very few. That is close to the empty guess, which scores binary accuracy around 0.9 with F1 0. The 91% describes the zeros.

## What to report

For multi-label genre prediction, report label density, micro and macro F1, subset accuracy, and the empty-guess baseline. If you report Hamming loss, put the baseline next to it.

```python
import numpy as np

def multilabel_scores(Y, P):
    Y, P = np.asarray(Y, bool), np.asarray(P, bool)
    tp = (Y & P).sum(); fp = (~Y & P).sum(); fn = (Y & ~P).sum()
    return {"hamming": float((Y != P).mean()),
            "subset_accuracy": float((Y == P).all(axis=1).mean()),
            "micro_f1": float(2 * tp / (2 * tp + fp + fn)) if tp + fp + fn else 1.0}
```
