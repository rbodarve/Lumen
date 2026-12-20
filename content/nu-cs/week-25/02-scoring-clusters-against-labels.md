---
id: w25-02-scoring-clusters-against-labels
title: "Scoring a clustering against known labels: contingency, purity and ARI"
week: 25
order: 2
minutes: 40
objectives:
  - build a contingency table between true groups and cluster labels
  - compute purity and explain why it rewards too many clusters
  - compute the adjusted Rand index and read 0 and 1 on its scale
  - explain why the silhouette score can prefer a wrong clustering of rings
sources:
  - {id: nu-ccadmacl, scope: "Activities/Midterm.ipynb (labelled shape datasets with a color column, part D side-by-side comparison, the DBSCAN search for a target cluster count)"}
verified: false
---
# Scoring a clustering against known labels: contingency, purity and ARI

The midterm compares three algorithms by looking at pictures. Pictures are a good start, but they cannot rank nine datasets × three algorithms, and they cannot tune a parameter. When true groups are known, as with the midterm's `color` column, you can score a clustering with a number. Such **external** scores are how clustering algorithms are compared on benchmarks.

## Cluster ids mean nothing

A clustering that calls the inner ring "1" and the outer ring "0" is exactly as good as one that does the reverse. So you cannot compare labels with `==`. Compare *partitions*: which points are grouped together.

## The contingency table

Count how many points of true group $i$ landed in cluster $j$:

```python
import pandas as pd
pd.crosstab(df["color"], df["cluster"])
```

Every external score is computed from this table. A perfect clustering has exactly one non-zero cell in each row and each column, after reordering.

## Purity

For each cluster, take the count of its most common true group, add these counts up and divide by n. Purity is easy to explain, but it has a fatal flaw: put every point in its own cluster and purity is 1. It rewards too many clusters, so never use it alone.

## The adjusted Rand index

The **Rand index** looks at all $\binom{n}{2}$ pairs of points. A pair *agrees* if both partitions put it together, or both put it apart. The Rand index is the share of agreeing pairs. Even random labels agree on many pairs, so the **adjusted** Rand index (ARI) subtracts what chance would give:

$$\text{ARI} = \frac{\text{index} - \text{expected index}}{\text{max index} - \text{expected index}},$$

where, with $n_{ij}$ the table cells and $a_i$, $b_j$ its row and column sums,

$$\text{index} = \sum_{ij} \binom{n_{ij}}{2}, \quad \text{expected} = \frac{\sum_i \binom{a_i}{2} \sum_j \binom{b_j}{2}}{\binom{n}{2}}, \quad \text{max} = \tfrac{1}{2}\left(\sum_i \binom{a_i}{2} + \sum_j \binom{b_j}{2}\right).$$

ARI is 1 for identical partitions, about 0 for random labels, and can be slightly negative. It does not care about label names or the number of clusters. In scikit-learn: `adjusted_rand_score(true, pred)`. A close cousin is normalised mutual information, `normalized_mutual_info_score`.

## Noise points

DBSCAN labels some points −1. `adjusted_rand_score` treats −1 as one more cluster, so many noise points are punished, which is usually what you want. Report the noise share next to the score anyway, because "ARI 0.8 with 30% noise" and "ARI 0.8 with 1% noise" are different results.

## Fixing the midterm's DBSCAN search

The notebook stops at the first eps and min_samples pair that yields the target *number* of clusters. With the labels available, search the grid and keep the pair with the **highest ARI**. Then the count is matched and the right points are grouped. The same score makes part D's comparison a table: rows are datasets, columns are algorithms, cells are ARI.

Be honest about what this measures. Tuning on the true labels shows how well an algorithm *can* do on a shape. It does not show how well you would do without labels.

## Without labels: a warning about internal scores

With real data there are no labels, so people use **internal** scores such as the silhouette (week 24). The silhouette rewards compact, well-separated blobs. It shares k-means' idea of a cluster.

Here is the size of the problem on two concentric rings, 16 points on a ring of radius 1 inside 40 points on a ring of radius 3:

| Labels | Silhouette | ARI against the truth |
|---|---|---|
| the true rings | 0.009 | 1 |
| k-means with k = 2 (cuts the plane in half) | 0.316 | −0.015 |

The silhouette prefers the wrong answer by a wide margin. Points on the outer ring are, on average, closer to the inner ring than to the far side of their own ring, so their silhouette values are negative. An internal score is only as good as its assumption about shape. When you choose a clustering without labels, look at it, and check it against what the clusters are for.
