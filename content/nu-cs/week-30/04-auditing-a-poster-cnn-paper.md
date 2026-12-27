---
id: w30-04-auditing-a-poster-cnn-paper
title: "Auditing a poster CNN paper: label separation, SMOTE on images and chance level"
week: 30
order: 4
minutes: 45
objectives:
  - explain how copying each poster once per genre leaks images across a random split
  - work out the best accuracy a one-label-per-image model can reach on duplicated rows
  - say why SMOTE on raw images makes blended posters, and name better options
  - compare macro scores with the chance level for six classes
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/manuscript+Timothy+Rainier+Andika (abstract, research questions, dataset of Kaggle and streaming posters, label separation, class counts, data reduction, SMOTE, modelling settings, validation and testing tables, threshold prediction, discussion)"}
verified: false
---
# Auditing a poster CNN paper: label separation, SMOTE on images and chance level

The longest reference in the folder is a 2024 journal paper that classifies film genres from posters with a small CNN, MobileNetV1 and MobileNetV2. Its research questions promise multi-label classification. Its pipeline quietly turns the problem into single-label classification, and several steps after that make the reported scores hard to interpret. Following the pipeline step by step is a good model for auditing any image-classification paper.

## The data

Training and validation posters come from a public Kaggle collection of IMDb posters from 1874 to 2018: 40,108 listed, 34,985 after missing image files are dropped. Test posters are 457 images taken from streaming platforms in 2022 and 2023. Six classes are used: action, drama, romance, crime, comedy and "other".

Testing on newer posters from a different source is a good design choice. It checks whether the model generalizes across time and platform, not only across a random split. The rest of the pipeline undoes much of that care.

## Step 1: label separation

Most films have more than one genre. The paper "separates" labels: a poster with action and comedy becomes two rows, the same image labelled action in one and comedy in the other. The 34,985 posters become 75,485 rows, about 2.16 rows per poster. The class counts add up to that total (one of them is printed as "comedy" twice; the second is presumably romance).

Then the rows are split at random, 70% training and 30% validation. Two problems follow:

1. **The same image lands on both sides.** A validation row from a poster with g genres has its image in training unless all g − 1 sibling rows also went to validation, which happens with probability 0.3^(g − 1). IMDb lists at most three genres per film; with an average of 2.16, every mix of one, two and three genres gives 73% to 75% of validation rows an identical image somewhere in the training rows. The validation score then partly measures memory of training images.
2. **The labels contradict each other.** The model sees one image with two different targets. A model that outputs one class per image can be right on at most one of those rows. So the best possible accuracy over all rows is one row per poster: 34,985 / 75,485 = 46%, even for a perfect model.

The fix is to split by poster, not by row, and to keep the problem multi-label: one sigmoid per genre, as lesson 03 showed. Splitting by a group key is what scikit-learn's `GroupShuffleSplit` and `GroupKFold` do.

## Step 2: reduce, then SMOTE

SMOTE on the full image data ran out of memory on a 51 GB machine, so the paper samples 7,300 rows (1,000 to 1,450 per class) and then applies SMOTE, reporting 6,869 rows with 1,143 per class.

The numbers do not fit. Oversampling adds rows, so the total should grow from 7,300, not shrink; and 6 × 1,143 is 6,858, not 6,869. Perhaps SMOTE ran on the training part only, but the paper does not say.

More important is what SMOTE does to images. It creates a new sample on the straight line between a sample and one of its nearest neighbours in feature space. For raw pixels, that is a cross-fade of two posters: a ghost image no designer made. The classes were already nearly balanced after the reduction (the largest is 1.45 times the smallest), so the oversampling was hardly needed. For images, the usual tools are class weights in the loss, or real augmentation (flips, crops, colour jitter) that produces plausible images.

## Step 3: the scores and chance level

Validation and testing tables report macro accuracy, precision, recall and F1. The best test model reaches 32% accuracy, 27% precision, 25% recall and 25% F1. In the validation summary (Table 4.7), four of the six models score 17% to 18% on all four metrics, and in testing the two CNN models stay between 15% and 22%.

With six classes, a model that guesses uniformly at random scores about 1/6, or 17%, on macro recall. The 17% to 18% models are at chance. The best model is above chance, but far from useful. The paper's discussion is frank that most models struggled, which is to its credit; the abstract's "effectiveness of the proposed approach in accurately classifying film genres" is not supported.

Two smaller points. The test posters keep all their genres ("label separation is not carried out"), while the model predicts one class; the paper does not say how a prediction counts as correct when a poster has three true genres. And the best model is called MobileNetV2 + SMOTE in the results table and MobileNetV1 + SMOTE in the classification report beneath it.

## What a reviewer would ask for

1. Split by poster before anything else; never let one image appear in two splits.
2. Keep the task multi-label and report the metrics from lesson 03, with the empty-guess baseline.
3. Replace SMOTE with class weights or augmentation.
4. Report chance level next to every macro score.
5. Keep the time-and-platform test set: it is the paper's best idea.

```python
from sklearn.model_selection import GroupShuffleSplit

# rows: one per (poster, genre); groups: the poster id of each row
split = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=0)
train_idx, val_idx = next(split.split(rows, groups=poster_ids))
```
