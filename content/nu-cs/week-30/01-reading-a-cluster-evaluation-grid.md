---
id: w30-01-reading-a-cluster-evaluation-grid
title: "Reading a cluster evaluation grid: three metrics, one winner?"
week: 30
order: 1
minutes: 40
objectives:
  - read a grid of methods and cluster counts scored by silhouette, Davies-Bouldin and Calinski-Harabasz
  - find the configurations that no other configuration beats on all three metrics
  - explain why a 'best model' chosen by one metric needs a rule fixed in advance
  - spot the same weaknesses in a second student paper's clustering table
sources:
  - {id: nu-ccadmacl, scope: "Paper/Figures/Clustering Evaluation Results (WITHOUT using genre information): the 20-row grid, best results per metric, best model saved"}
  - {id: nu-ccadmacl, scope: "Paper/References/Market-Metric-Trend-Analysis-Using-Machine-Learning (abstract scores, data pre-processing, experimental setup with k-means n_clusters 5 and PCA at 80% variance)"}
verified: false
---
# Reading a cluster evaluation grid: three metrics, one winner?

The paper's figures folder holds the raw output behind its clustering table: a text file titled "Clustering Evaluation Results (WITHOUT using genre information)". It scores four methods (k-means, hierarchical, BIRCH and a Gaussian mixture) at 2 to 6 clusters, so 20 rows, by three internal metrics. It then prints the best row per metric and saves the k-means model with the best silhouette as a pickle file.

This lesson reads that grid the way a reviewer would, then applies the same reading to a second student paper from the reference folder.

## Three metrics, three directions

| Metric | Better when | Measures |
|---|---|---|
| Silhouette | higher (−1 to 1) | how much closer each point is to its own cluster than to the nearest other |
| Davies-Bouldin (DBI) | lower (0 up) | average worst-case ratio of cluster spread to centre distance |
| Calinski-Harabasz (CHI) | higher (0 up) | between-cluster dispersion over within-cluster dispersion, adjusted for k |

The grid's "best results" block gets the directions right: best silhouette is k-means with 2 clusters (0.323), best DBI is k-means with 5 (0.996), best CHI is k-means with 2 (18,141). Two metrics pick k = 2 and one picks k = 5.

## Configurations nobody beats

One row dominates another if it is at least as good on all three metrics and strictly better on one. The rows that no other row dominates form the Pareto set. In this grid it holds three rows: k-means with 2, 3 and 5 clusters. Every hierarchical, BIRCH and Gaussian mixture row is beaten on all three metrics by some k-means row.

That is a stronger and more honest statement than "k-means with 2 clusters is best". The grid supports "k-means beats the other three methods here". It does not pick k: the choice between 2, 3 and 5 depends on which metric you trust, and the three rows differ only a little (silhouette 0.323, 0.316, 0.304).

The three metrics agree broadly on the ordering. Their rank correlations over the 20 rows range from 0.77 to 0.86. They disagree most where it matters, at the top.

## A rule fixed before the run

The script saves the silhouette winner. If the rule "highest silhouette wins" was decided before the run, that is fine. If it was chosen after seeing that two of three metrics favour k = 2, the choice is a mild form of picking the score that suits the story. State the rule first, in the methods section, and keep the runner-ups in the paper.

Two more things in the grid deserve a sentence in any write-up:

- **The Gaussian mixture rows are poor on every metric**, with silhouette falling to −0.011 at 6 components. A negative mean silhouette says many points sit closer to another cluster than to their own. All three metrics are distance-based and reward round, separated groups, so they are biased against a method that fits elongated, overlapping Gaussians. The mixture's own log-likelihood or BIC would judge it on its own terms.
- **This run is a third set of numbers.** The drafts in week 29 reported 0.324 and 0.322 for the same configuration; this file says 0.323. Each run sampled different rows.

## A second paper: the same pattern

The reference folder includes a market-analysis paper by other students that uses the same pipeline: label-encode the categorical columns, standardize, PCA to 80% of the variance, then k-means with 5 clusters. Its abstract reports "the largest Silhouette Score (0.2107) and Davies-Bouldin Index (1.5049)" and calls the clusters well separated and compact.

Three readings to check:

1. **The largest DBI is the worst DBI.** Lower is better. A paper that reports its largest DBI as a strength has the direction backwards.
2. **A silhouette of 0.21 is weak.** Week 29 showed that splitting a single Gaussian with no groups at all scores about 0.34. "Well separated" needs a much higher value or a baseline.
3. **Label encoding plus scaling invents an order.** Codes 0, 1, 2… for item categories become distances after standardizing, so "Electronics" ends up closer to "Food" than to "Toys" for no reason except the alphabet. One-hot encoding avoids that.

The dataset also has "Total Spent". The paper does not define it, but the name suggests Quantity times Price per Unit. If so, it is a column derived from two others: it adds no information but can tilt the PCA, as BMI did in the lifespan deck. The paper also still contains a "(TO BE CONTINUE)" placeholder in its literature review.

```python
def dominates(a, b):
    """a, b: (silhouette, dbi, chi). True if a is at least as good everywhere and better somewhere."""
    at_least = a[0] >= b[0] and a[1] <= b[1] and a[2] >= b[2]
    better = a[0] > b[0] or a[1] < b[1] or a[2] > b[2]
    return at_least and better
```
