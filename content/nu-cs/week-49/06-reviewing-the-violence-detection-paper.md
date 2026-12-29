---
id: w49-06-reviewing-the-violence-detection-paper
title: "Reviewing the violence-detection paper, versions 1 to 4"
week: 49
order: 6
minutes: 35
objectives:
  - trace what changed between the four versions of the final-project paper
  - check the paper's claims against its own tables and against the rubric
  - judge whether two validation accuracies differ by more than their noise
  - split video data by video, not by frame, so no clip leaks into validation
sources:
  - {id: nu-ccdeplrl, scope: "Final Project (Violence Detection)/Paper/Paper_ViolenceDetection_v1.pdf, v2.pdf, v3.pdf and v4_Final.pdf (title, abstract and index terms; I Introduction and I.A Objectives (v4 only); II Related Work; III Methodology: dataset, preprocessing, MobileNetV2 base and the Conv1D, GRU and TSM variants, Android app; Table I hyperparameters; IV Results: Table II accuracies and losses, Figs. 2-6 training curves (v3 and v4); V Conclusion; References [1]-[11]); Requirements/Rubric_CCDEPLRL_ProjectSpecifications.pdf; Week 9/CCDEPLRL_Project_Draft.pdf."}
verified: false
---
# Reviewing the violence-detection paper, versions 1 to 4

The course ends with a team project: a deep-learning model, a prototype app and an IEEE-style paper. This lesson reviews the project team's paper the way a conference reviewer would. Its aim is to practise reviewing, not to grade the team. Every point below comes from the paper's own text and tables, the rubric, or a calculation you can repeat.

## What the paper does

The title is "Real-Time Violence Recognition in Videos via Deep Learning on Android". The final version describes this pipeline:

```
Kaggle "Real Life Violence Situations"   2,000 clips, 4–8 s, Violence / NonViolence
        │  sample 8 frames per clip, resize to 128×128
        ▼
MobileNetV2 on each frame ───────────────▶ temporal head ──▶ sigmoid: P(violence)
                                            ├ base: frame features pooled
                                            ├ Conv1D over the 8 frames
                                            ├ GRU over the 8 frames
                                            └ TSM (temporal shift module)
        ▼
TFLite model in an Android app (CameraX, rolling buffer of 8 frames)
```

## Four versions

| version | change |
|---|---|
| v1 | first full text |
| v2 | same text as v1 |
| v3 | adds Figs. 2–6, the training curves |
| v4 | adds section I.A, "Objectives" |

The results tables are the same in all four versions. The paper grew around them, but no new experiment was added.

## The results

Table II reports, for each model, accuracy and loss on the training and validation data:

| model | train acc | val acc | train loss | val loss |
|---|---|---|---|---|
| base | 92.52% | 91.74% | 0.1953 | 0.2128 |
| Conv1D | 99.84% | **97.70%** | 0.0009 | **0.1049** |
| GRU | 99.93% | 94.38% | 0.0008 | 0.3754 |
| TSM | 99.93% | 94.25% | 0.0007 | 0.3909 |

Three readings:

1. Every temporal head beats the base model. Information across frames helps.
2. GRU and TSM drive training loss to almost 0 while validation loss rises to about 0.38. That gap is overfitting, even with dropout and L2.
3. Conv1D has the best validation accuracy and the lowest validation loss.

## Is 97.70% really better than 94.38%?

A validation accuracy is an estimate from a finite set of clips. Its standard error is √(acc·(1 − acc)/n), where n is the number of validation clips. The paper does not give n. Assume a 20% split of 2,000 clips, so n = 400:

| model | val acc | standard error (n = 400) |
|---|---|---|
| Conv1D | 97.70% | 0.75 points |
| GRU | 94.38% | 1.15 points |
| TSM | 94.25% | 1.16 points |

- **GRU vs TSM.** They differ by 0.13 points. Two standard errors of the difference is 2·√(1.15² + 1.16²) = 3.3 points. The two models cannot be told apart.
- **Conv1D vs GRU.** They differ by 3.32 points. Two standard errors of the difference is 2·√(0.75² + 1.15²) = 2.74 points. The gap is larger, so it is probably real, but only just.

Two cautions:

1. Each number comes from one training run. A different random seed could move each accuracy by about a point.
2. All models are scored on the same clips, so their errors are correlated. A paired test such as McNemar's test, on the clips where the two models disagree, is the sharper tool.

The paper should report n, and ideally a mean and spread over three seeds.

## Claims that the paper's own text contradicts

- **"Identical settings."** The methodology says all variants were trained "under identical settings" for a fair comparison. Table I shows they were not. Batch size is 16, 8, 4 and 8. Epochs are 50, 30, 20 and 30. The base model uses 224×224 input and L2 = 0.0005; the others use 128×128 and L2 = 0.001.
- **Epochs.** Table I lists 50, 30, 20 and 30 epochs, but the x-axes of Figs. 2–6 end after about 8 to 13 epochs. The paper never mentions early stopping, so a reader cannot tell how long each model actually trained.
- **Base model input size.** Table I trains the base model at 224×224, but the app feeds 128×128 frames. If the deployed base model sees smaller frames than it was trained on, its accuracy on the phone is unknown.
- **The abstract describes the wrong project.** The abstract and index terms still describe a CNN + LSTM evaluated "on benchmark datasets", which is the draft's plan. The objectives promise the Hockey Fight and Violent-Flows datasets and comparisons with handcrafted-feature baselines. The experiments use one Kaggle dataset, MobileNetV2 heads and no baseline of that kind.

## What the rubric asked for and the paper lacks

Compare with the checklist in lesson 5:

| rubric item | in v4? |
|---|---|
| class distribution and exploratory analysis | no |
| how the data were split; a test set | no; validation only |
| parameter count of each model | no |
| final precision, recall, F1, confusion matrix | no; Figs. 4–6 plot precision and recall per epoch, but Table II reports only accuracy and loss |
| training curves | yes (v3 onwards) |
| effect of each technique (dropout, L2, early stopping) | no ablation |
| prototype | yes; but no measured speed (FPS) or model size |

Missing F1 matters less if the classes are balanced. The paper never says whether they are.

## Leakage: split by video

The paper does not say how it split the data. One easy mistake is to cut each clip into 8-frame windows first and then split the windows at random. Windows from the same video then land on both sides of the split. The validation clips look almost like training clips, and validation accuracy rises without the model generalizing.

The fix is a group split: pick validation **videos**, then take all their windows. Week 30, lesson 4 used scikit-learn's `GroupShuffleSplit` for the same problem with posters. Exercise 2 builds the split by hand.

## References to check

A reviewer would ask the team to check these entries against the original sources. These are open questions, not proven errors:

- [3] is described as combining CNNs and RNNs. The cited large-scale video paper by Karpathy et al. (2014) fused CNN features over time, with no recurrent network.
- [4] gives a volume and a year that do not belong together.
- [5] could not be matched to a published paper under the details given.
- [6] gives the page range "pp. 0–0".
- [8] is listed as "Anonymous", with only a GitHub link.
- [9] is cited for a MobileNetV2 + BiLSTM result, but its title describes ShuffleNet.

Look up each reference by its DOI or arXiv number before submitting. An unchecked reference list is the quickest way for a reviewer to lose trust in a paper.

## A short revision plan

1. State the split, n and the number of runs. Add a test set that the team never touches during tuning.
2. Retrain all four models under truly identical settings, or remove the "identical" claim.
3. Report precision, recall, F1 and a confusion matrix.
4. Measure the app: model size in MB and frames per second on one named phone.
5. Rewrite the abstract and objectives to match the experiments.
6. Verify every reference.

## Summary

- Versions 2–4 added figures and objectives around unchanged results.
- Conv1D's lead over GRU is about 1.2 times the two-standard-error threshold (n = 400 assumed). GRU and TSM cannot be told apart.
- A claim of "identical settings" must match the hyperparameter table.
- Split video data by video, never by frame window.
- The rubric's Completeness list is the best review checklist for the team's own paper.
