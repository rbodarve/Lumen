---
id: w19-04-revising-song-paper
title: "Revising a project paper: the song-popularity study, a missing baseline and what undersampling really did"
week: 19
order: 4
minutes: 45
objectives:
  - review a project paper against the guide's questions and list concrete revisions
  - explain why undersampling a regression target shifts predictions, and connect it to the paper's two test sets
  - show why a mean baseline is needed before an RMSE can be called good
  - separate what cross-validation does from what the paper claims it does
sources:
  - {id: nu-ccmaclrl, scope: "Week 14/Paper_SongPopularity_v5_FinalRevised.pdf (abstract, methodology: data, undersampling, RFE, training procedure, metrics; results tables I and II; conclusion)"}
  - {id: nu-ccmaclrl, scope: "Week 12/Machine_Learning_Paper_Guide.pdf (results and discussion, baselines)"}
verified: false
---
# Revising a project paper: the song-popularity study, a missing baseline and what undersampling really did

The Week 14 folder holds five versions of a course project paper: decision-tree and random-forest regression predicting Spotify song
popularity (0–100) from twelve audio features. Reviewing a real project paper against lessons 1–3 is the fastest way to learn what
reviewers look for. The final revised version is solid in structure. Here is what a further revision would fix, from most to least
important.

## What the study did

```
train: Kaggle songs (30 000 rows) ──► 3 variants: no undersampling (N),
                                       standard: keep 10% of popularity-0 songs (S),
                                       multiple: keep 40% of popularity 0–5 songs (M)
      ──► decision tree (DTR) and random forest (RFR), KFold cross-validation
test 1: "Standard Tracks" (114 000 songs, 18.2% with popularity 0–5)
test 2: "Top Tracks"     (2 000 songs, 9% with popularity 0–5)
```

Results (RMSE): on Standard Tracks the best is RFR-N (24.30); on Top Tracks the best is RFR-M (25.90). The abstract reports only the
second.

## 1. Undersampling shifted the predictions; it did not "rebalance classes"

The paper treats low popularity as a class imbalance problem. But this is regression: there are no classes, only a distribution of
target values. Removing many low-popularity songs from the training data moves that distribution up, and a model trained on it predicts
higher values for every song.

A simulation reproduces the paper's pattern exactly. Train a random forest on 20 000 synthetic songs with 18% near zero, with and without
keeping only 40% of the songs at 0–5, and test on two sets like the paper's:

| training data | mean prediction | RMSE, test with 18% low | RMSE, test with 9% low |
|:--|--:|--:|--:|
| no undersampling | 41.4 | **23.63** | 20.87 |
| undersampled (40% of 0–5 kept) | 46.3 | 24.05 | **20.35** |
| true mean of the test set | 41.6 | | 45.7 |

Undersampling wins on the test set that has fewer low songs, and loses on the one that matches the training distribution: the same
reversal as the paper's Tables I and II. Nothing was learned better. The model was simply moved towards the test set's average. The
honest conclusion is that **the best training distribution depends on the test distribution**, and a real deployment must know which one
it faces.

## 2. No baseline

Is an RMSE of 24.30 good? Predicting the training mean for every song gave an RMSE of 26.0 on the simulation's first test set and 24.2
on the second. If the real data behaved similarly, the forest would beat the trivial predictor by a few points at most. The paper cannot
tell, because it has no baseline row. One line of code adds it (`DummyRegressor()`), and the guide asks for it explicitly (section G).

## 3. Report every test set in the abstract

The abstract names RFR-M's 25.90 as "the most accurate prediction". On the larger, more typical test set, RFR-N scored 24.30, and RFR-M
26.00. Choosing the best of twelve cells across two tables and reporting only it is the optimistic selection from lesson 3. State both
results and the reversal; it is the paper's most interesting finding.

## 4. Smaller fixes

- **Terminology.** The abstract calls undersampling and RFE "feature extraction techniques". Undersampling removes *rows*; RFE
  selects *columns*; neither extracts features.
- **RFE has no results.** The abstract lists three techniques, but the results tables only compare undersampling variants. Either
  report RFE or remove it from the abstract.
- **What cross-validation does.** The training procedure says KFold is used "to reduce variance and improve model accuracy".
  Cross-validation *estimates* accuracy; it does not improve it (week 17). If it was used to choose hyperparameters, say which and
  report the grid.
- **Table headers.** Both tables are titled "predictive accuracy" with a column "Accuracy" above RMSE and MAE. Call them "error".
- **Formula symbols.** The RMSE and MAE definitions call y the prediction and ŷ the observed value; the usual convention is the reverse.
- **RMSE and MAE disagree.** In Table II, DTR-M has a higher RMSE than DTR-S (38.77 vs 34.15) but a lower MAE (26.34 vs 27.48): DTR-M
  makes fewer typical errors but some very large ones. The discussion could explain this instead of using only one metric to rank.
- **Different sources.** Training and test songs come from three different datasets, collected at different times; popularity on
  Spotify changes over time. That is a limitation to state.

## How to use this lesson for your own paper

Run your draft through four questions before you submit:

1. Is there a baseline row in every results table?
2. Does each claimed improvement hold on every test set, or only on the one you report?
3. Does every technique in the abstract have a result?
4. Are the words right: rows vs features, estimating vs improving, error vs accuracy?
