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
  - check whether test rows also appear in the training data
sources:
  - {id: nu-ccmaclrl, scope: "Week 14/Paper_SongPopularity_v5_FinalRevised.pdf (abstract, methodology: data, undersampling, RFE, training procedure, metrics; results tables I and II; conclusion)"}
  - {id: nu-ccmaclrl, scope: "Week 12/Machine_Learning_Paper_Guide.pdf (results and discussion, baselines)"}
verified: false
---
# Revising a project paper: the song-popularity study, a missing baseline and what undersampling really did

The Week 14 folder holds five versions of a course project paper: decision-tree and random-forest regression predicting Spotify song
popularity (0–100) from twelve audio features. Reviewing a real project paper against lessons 1–3 is the fastest way to learn what
reviewers look for. The final revised version is solid in structure. All three of its datasets are public, so Lumen reran the study on
them. Here is what a further revision would fix, from most to least important.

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

The rerun used the same twelve features, the 28 356 training songs left after dropping repeated track IDs, a default decision tree and a
100-tree random forest (`random_state=0`). It adds the row the paper lacks: predicting the training mean for every song.

| model | Standard Tracks: paper | rerun | Top Tracks: paper | rerun |
|:--|--:|--:|--:|--:|
| RFR-N (no undersampling) | 24.30 | 23.64 | 28.95 | 24.80 |
| RFR-S (standard) | 25.34 | 24.48 | 26.99 | 23.32 |
| RFR-M (multiple) | 26.00 | 24.67 | 25.90 | **22.94** |
| DTR-N | 32.97 | 32.75 | 37.63 | 30.04 |
| training mean, no undersampling | – | **23.12** | – | 29.61 |

The rerun reproduces the paper's pattern: forests beat trees by five to nine points, RFR-N wins on Standard Tracks and RFR-M on Top
Tracks. The exact numbers differ because the paper's seeds and settings are not reported (lesson 2).

## 1. Undersampling shifted the predictions; it did not "rebalance classes"

The paper treats low popularity as a class imbalance problem. But this is regression: there are no classes, only a distribution of
target values. Removing many low-popularity songs from the training data moves that distribution up, and a model trained on it predicts
higher values for every song.

The rerun shows it. The two test sets have very different averages:

| songs | mean popularity |
|:--|--:|
| Standard Tracks (test) | 33.2 |
| training, no undersampling | 39.3 |
| training, multiple undersampling | 43.2 |
| Top Tracks (test) | 59.9 |

The forest's predictions rise with the training mean: on Standard Tracks, their average goes from 39.7 (RFR-N) to 43.1 (RFR-M). That
moves them towards Top Tracks' average and away from Standard Tracks'. Undersampling therefore wins on Top Tracks and loses on Standard Tracks: the
reversal in the paper's Tables I and II. Nothing was learned better. The model was simply moved towards the test set's average. The
honest conclusion is that **the best training distribution depends on the test distribution**, and a real deployment must know which one
it faces.

## 2. No baseline, and the baseline wins

Is an RMSE of 24.30 good? On Standard Tracks, predicting the training mean (39.3) for every song gives an RMSE of **23.12**. That is lower
than every model in the rerun and lower than the paper's best. The forest is ahead only on MAE, and barely (18.81 against 19.19). On the
larger, more typical test set, twelve audio features add almost nothing to a constant. That matches the weak R² of 0.202 that the
Spotify paper's review reports (lesson 1). The paper cannot see this, because it has no baseline row. One line of code adds it
(`DummyRegressor()`), and the guide asks for it explicitly (section G).

## 3. Half the Top Tracks songs are in the training data

On Top Tracks the forest does beat the mean (22.94 against 29.61). But 1 026 of the 2 000 Top Tracks songs have the same artist and
title as a song in the training file. Standard Tracks shares at least 6 682 rows with it. Split Top Tracks into seen and unseen songs:

| Top Tracks songs | RFR-N RMSE | training mean RMSE |
|:--|--:|--:|
| 1 026 also in training | 24.36 | 32.98 |
| 974 not in training | 25.25 | 25.60 |

Almost all of the forest's advantage comes from songs it was trained on. On new songs it is barely better than the constant. Before
scoring, remove test rows that also appear in training (match by track ID, or by artist and title), and report how many you removed.
This is week 18's near-copy leak in another form.

## 4. Report every test set in the abstract

The abstract names RFR-M's 25.90 as "the most accurate prediction". On the larger, more typical test set, RFR-N scored 24.30, and RFR-M
26.00. Choosing the best of twelve cells across two tables and reporting only it is the optimistic selection from lesson 3. State both
results and the reversal; it is the paper's most interesting finding.

## 5. Smaller fixes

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
- **Duplicates.** The paper says duplicates were excluded, but its 114 000 Standard Tracks rows still hold 24 259 repeated track IDs:
  the file lists a song once per genre.
- **Different sources.** Training and test songs come from three different datasets, collected at different times; popularity on
  Spotify changes over time. That is a limitation to state.

## How to use this lesson for your own paper

Run your draft through five questions before you submit:

1. Is there a baseline row in every results table, and does the model beat it?
2. Does each claimed improvement hold on every test set, or only on the one you report?
3. Does every technique in the abstract have a result?
4. Are the words right: rows vs features, estimating vs improving, error vs accuracy?
5. Do any test rows also appear in the training data?
