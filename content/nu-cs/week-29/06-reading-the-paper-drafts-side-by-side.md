---
id: w29-06-reading-the-paper-drafts-side-by-side
title: "Reading the paper drafts side by side: drifting numbers and claims"
week: 29
order: 6
minutes: 45
objectives:
  - compare the same table across drafts and decide which changes need an explanation
  - explain why an unseeded sample makes every number in a paper drift between runs
  - show with a simulation that DBSCAN finding one cluster does not mean the data are homogeneous
  - keep a results log that ties each table to its data sample, seed and code version
sources:
  - {id: nu-ccadmacl, scope: "Paper/Drafts (the earliest 'Genre Prediction' draft, the IEEE template drafts, the revised draft and the 'Using Clustering and PCA' drafts: titles, data collection and pre-processing, DBSCAN settings, explained variance and loadings tables, clustering evaluation table, validation metrics, discussion of DBSCAN and GMM)"}
verified: false
---
# Reading the paper drafts side by side: drifting numbers and claims

Week 26 reviewed the final version of the poster paper. The course folder also holds its drafts: an early version titled "Genre Prediction of Television Show Posters", several versions in the conference template, and a revised version. Comparing drafts is a different skill from reviewing one paper. A single paper can only be checked against itself. Two drafts of one study can be checked against each other, and every difference either has a reason or reveals a gap in the process.

This lesson reads the drafts side by side and lists what changed, what did not, and what that says about how the results were produced.

## The title

The titles move from "Genre Prediction of Television Show Posters: An Unsupervised Learning Approach…" to "Using Clustering and PCA to Predict TV Show Attributes from Visual Features of Posters" and then to "…Predict TV Show Genres From Visual Features of Posters". Every version says "predict". The method never predicts: genre is left out of PCA and clustering, and only mapped onto the clusters afterwards. The earliest draft's own conclusion is that the mapping is not a good predictor of genre.

A title should name what the study did, for example "Do TV poster colours cluster by genre? PCA and clustering on 50,000 IMDb posters". A title that promises prediction invites a reader to look for a test set and an accuracy, and the paper has neither.

## Numbers that changed

The explained variance table differs between the earliest and a later draft:

| Component | Earliest draft | Later draft |
|---|---|---|
| PC1 | 0.5449 | 0.5443 |
| PC2 | 0.1739 | 0.1747 |
| PC3 | 0.1591 | 0.1580 |

The weights change in the third decimal, and one tiny weight changes sign (lesson 05). The k-means result for two clusters changes too:

| Metric | Earliest draft | Later draft | Relative change |
|---|---|---|---|
| Silhouette | 0.324 | 0.322 | 0.6% |
| Davies-Bouldin | 1.149 | 0.996 | 13.3% |
| Calinski-Harabasz | 18,346 | 18,008 | 1.8% |

The small changes in PCA fit one explanation: the pipeline draws 50,000 of the available rows at random with no fixed seed, so each run uses a different sample. That alone would also move the cluster scores a little. It does not obviously explain a 13% change in Davies-Bouldin next to a 0.6% change in silhouette. Something else may have changed between runs (a feature, a scaling step, the number of components), and neither draft says what. The earliest draft does not even agree with itself: its conclusion quotes a Davies-Bouldin index of 1.003 and a Calinski-Harabasz index of 18,306, while its own table gives 1.149 and 18,346.

## Numbers that did not change

The validation table is identical in every draft: NMI 0.019, ARI 0.008, purity 0.337. The clusters changed between runs, so either the validation step was not rerun, or its scores moved by less than the third decimal. The drafts do not say which. A reader cannot tell whether the genre comparison belongs to the clusters described next to it.

## Counts that do not add up

The data section reports 99,536 downloaded posters and a metadata table of 59,276 rows, of which 50,000 are used. There are more posters than shows, and no draft explains why: duplicates, seasons, failed matches? The same section says missing values were removed "to ensure the quality of training and testing data". A clustering study has no training and testing split; the phrase looks like a leftover from a supervised template. Week 26 found other leftovers in the final version.

## "DBSCAN found one cluster, so the data are homogeneous"

The earliest draft drops DBSCAN because it found a single cluster, and concludes that the feature data are densely packed and homogeneous. The settings were eps from 0.3 to 1.0 and min_samples 5, chosen from the look of a PC1-PC2 scatter plot.

One cluster does not imply homogeneous data. With tens of thousands of points, even sparse regions between groups hold enough points to form a chain of core points, and DBSCAN joins everything the chain reaches. A simulation shows it: two standard Gaussian blobs in three dimensions, 10,000 points each (`np.random.default_rng(0)`), centres 6 standard deviations apart. With min_samples 5 and eps 0.5, 0.7 or 1.0, DBSCAN puts at least 19,747 of the 20,000 points in one cluster; at eps 0.5 it adds two specks of 6 and 3 points. Only at 8 standard deviations apart does it return two large clusters at every one of these eps values. A clearly two-group dataset passed the draft's test for homogeneity.

The draft also groups the Gaussian mixture model with DBSCAN as "density-based". A Gaussian mixture is usually classed as a distribution-based (model-based) method: it fits a sum of Gaussian shapes. Its weak scores are evidence about how well Gaussian shapes fit the data, not about density.

The same caution holds for the winning score. Week 26 noted that silhouette often prefers two clusters on data without clusters. For scale: k-means with two clusters on a single Gaussian with the same three variances as the paper's components (6 × 0.5443, 6 × 0.1747 and 6 × 0.1580; 5,000 points, `default_rng(0)`), with no groups at all, scores a silhouette of 0.335, higher than the paper's 0.322.

## What would make the drafts comparable

Each problem above has the same root: a table without a record of how it was produced. A results log fixes this. For every table that goes into a draft, record:

1. the data file and its size, or a hash of it;
2. the random seed for every sampling step and every model;
3. the code version (a git commit);
4. the date, and the table itself.

With such a log, the Davies-Bouldin change becomes a diff between two commits, and a stale validation table is visible at once. Fix the seed for the 50,000-row sample, and two runs of the same code give the same numbers, so any change between drafts has a cause you can name.

```python
import numpy as np

def sample_ids(ids, n, seed):
    """Choose the same n ids every time for a given seed."""
    rng = np.random.default_rng(seed)
    chosen = rng.choice(np.asarray(ids), size=n, replace=False)
    return sorted(chosen.tolist())
```
