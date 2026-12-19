---
id: w23-03-bias-robustness-and-fair-evaluation
title: "Bias, robustness and fair evaluation"
week: 23
order: 3
minutes: 45
objectives:
  - audit a model's error rates by group and under hard conditions
  - name four sources of bias (data scale, filters, annotators, compression)
  - compare three ways to reduce bias, and explain why explanations can be gamed
  - explain how a model can learn to say "I don't know" on unfamiliar inputs
  - set up a fair comparison and compute nDCG for a graded ranking
sources:
  - {id: tb-children-and-people-with-darker-skin-face-higher-street-risks-with-object-detectors-research-finds, scope: "Whole post"}
  - {id: tb-research-shows-that-training-on-larger-datasets-can-increase-social-bias, scope: "Whole post"}
  - {id: tb-crawl-the-web-absorb-the-bias, scope: "Whole post"}
  - {id: tb-ai-knows-who-labeled-the-data, scope: "Whole post"}
  - {id: tb-choose-the-right-annotators, scope: "Whole post (jury learning)"}
  - {id: tb-smaller-models-bigger-biases, scope: "Whole post"}
  - {id: tb-gender-bender, scope: "Whole post (Double-Hard Debias)"}
  - {id: tb-bias-fighter, scope: "Whole post (BR-Net)"}
  - {id: tb-correct-n-contrast, scope: "Whole post"}
  - {id: tb-bias-goes-undercover, scope: "Whole post"}
  - {id: tb-right-sizing-confidence, scope: "Whole post (VOS)"}
  - {id: tb-cats-cured-of-covid, scope: "Whole post"}
  - {id: tb-misleading-metrics, scope: "Whole post"}
  - {id: tb-leveling-the-playing-field, scope: "Whole post"}
  - {id: tb-toward-better-video-search, scope: "Whole post"}
verified: false
---
# Bias, robustness and fair evaluation

A model with high average accuracy can still fail one group of people, fail in the dark, or be confidently wrong on inputs it has never
seen. And a paper can report progress that is not there. This lesson collects the week's posts on finding and fixing these failures.

## Audit by group and by condition

A study tested eight pedestrian detectors on more than 8,000 street photos labelled by skin tone, age group and gender
(tb-children-and-people-with-darker-skin-face-higher-street-risks-with-object-detectors-research-finds):

- Six detectors found light- and dark-skinned people about equally well. Two, YOLOX and RetinaNet, were about 31% and 28% less likely
  to detect darker-skinned people.
- In **low contrast and low brightness**, darker-skinned pedestrians were less likely to be detected by every model.
- All eight models did worse on **children** than on adults.

The method is the lesson. Report the error rate **per group**, and per group **under hard conditions** (night, rain, blur). An average over
everyone hides exactly the cases that hurt people.

## Where bias comes from

1. **Scale without curation.** LAION-2B, five times larger than LAION-400M, held a significantly larger share of hateful text, and a CLIP
   model trained on it was more likely to put demeaning labels on faces in the study's test set: the probability of the label "human being"
   fell from 18.6% to 9.4% (tb-research-shows-that-training-on-larger-datasets-can-increase-social-bias). Bigger is not automatically
   fairer.
2. **The filter.** LAION kept image-text pairs that CLIP scored as matching. CLIP was itself trained on web data, so the filter passes its
   own stereotypes into the next dataset (tb-crawl-the-web-absorb-the-bias). Audit the data, not only the model.
3. **Annotators.** In crowdsourced datasets, a few dozen people may write most examples. A model given the annotator's ID did 4% better,
   and could often guess the annotator from the text: it learns their style, not only the task (tb-ai-knows-who-labeled-the-data).
   **Jury learning** models each annotator separately; you then choose the "jury" whose views should count for a decision, for example a
   demographic mix. Predicting individual annotators' labels, it reached a mean absolute error of 0.61 against 0.9 for a model of the
   average annotator (tb-choose-the-right-annotators).
4. **Compression.** Pruning keeps average accuracy but hurts rare classes. On a face dataset, pruning 95% of weights raised false
   "blond" predictions for women (14% of the data) by 6.3%, but for blond men (under 1% of the data) by 49.5%
   (tb-smaller-models-bigger-biases). Re-run the group audit after every pruning or quantization step (lesson 1).

## Reducing bias

| Method | Idea |
|---|---|
| Double-Hard Debias | remove a gender direction from word embeddings, after first removing a direction that tracks word frequency and confuses the gender axis (tb-gender-bender) |
| adversarial training (BR-Net) | a second network tries to predict the protected attribute (e.g. skin tone) from the features; the feature extractor learns to defeat it (tb-bias-fighter) |
| Correct-n-Contrast | find misclassified examples, then pull together representations of same-label examples that look different (a cow on grass and a cow on sand), so the model stops relying on the background (tb-correct-n-contrast) |

**Explanations can be gamed.** LIME and SHAP explain a model by perturbing inputs and fitting a simple model to the answers. Perturbed
inputs look different from real ones. A malicious system can detect them and answer with a harmless model, while it uses race or gender on
real inputs (tb-bias-goes-undercover). An explanation is evidence, not proof; audit outcomes by group as well.

## Knowing when you do not know

Classifiers spread their decision regions into empty space, so an input unlike anything in training still gets a confident label.

- **VOS** synthesizes "virtual outliers" in feature space, in the low-density edges of each class, and trains the detector to give them
  a low score. Detection quality stayed the same and false positives on unfamiliar objects fell (tb-right-sizing-confidence).
- A model trained on chest X-rays for Covid-19 also labelled photos of cats and dogs, a test of how it handles inputs from nowhere near its
  training data. A probabilistic version that estimates its own uncertainty gave such inputs low confidence (tb-cats-cured-of-covid).

In production, route low-confidence inputs to a person or a fallback; do not hide the uncertainty.

## Fair comparisons

- **Hold everything else fixed.** Re-implemented with the same backbone, hyperparameter budget and validation splits, deep metric
  learning methods showed little real progress since 2006 (tb-misleading-metrics). Many reported gains came from better backbones or
  tuning.
- **Standardize the protocol.** With fixed rules for Atari reinforcement learning and scores normalized from random play to the human
  world record, the state-of-the-art Rainbow-IQN reached only 31% of the best human scores on average, and beat humans in 4 of 58 games
  (tb-leveling-the-playing-field).
- **Grade relevance, not just hit or miss.** For text-to-video search, a ranked result can be partly relevant. Graded relevance with
  **nDCG** rewards putting the most relevant items first (tb-toward-better-video-search).

nDCG for the top $k$ results with graded relevances $rel_1, rel_2, \dots$ in ranked order:

$$\text{DCG@}k = \sum_{i=1}^{k} \frac{rel_i}{\log_2(i + 1)}, \qquad \text{nDCG@}k = \frac{\text{DCG@}k}{\text{DCG@}k \text{ of the ideal order}}$$

The ideal order sorts the same relevances from high to low, so nDCG is 1 for a perfect ranking.

## Summary

- Report errors per group and per hard condition; averages hide the failures that matter.
- Bias enters through uncurated scale, model-based filters, few annotators, and compression.
- Debiasing embeddings, adversarial training and contrastive correction reduce bias; explanations like LIME and SHAP can be fooled.
- Outlier synthesis and uncertainty estimates let a model flag inputs it does not know.
- Fair comparisons fix the backbone, tuning and protocol; nDCG grades rankings with partial relevance.
