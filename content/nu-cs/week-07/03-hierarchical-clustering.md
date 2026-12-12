---
id: w07-03-hierarchical-clustering
title: "Clustering as optimisation, and hierarchical clustering"
week: 7
order: 3
minutes: 40
objectives:
  - state clustering as an optimisation problem with a dissimilarity objective and a constraint
  - run agglomerative hierarchical clustering by hand on a small distance table
  - compare single, complete and average linkage
  - read a dendrogram and cut it to get a chosen number of clusters
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/MIT Slides/Clustering.pdf (6.0002 lecture 12: clustering is an optimisation problem, hierarchical clustering, linkage metrics, example with city distances, properties)"}
verified: false
---
# Clustering as optimisation, and hierarchical clustering

Clustering is **unsupervised**: there are no labels, only feature vectors. The goal is to group similar examples, so that each group
can be studied, named or treated differently: customer segments, document topics, gene families.

## Clustering is an optimisation problem

"Similar examples together" needs a number. The **variability** of a cluster $c$ with mean $\bar c$ is the sum of squared distances
of its members to the mean, and the **dissimilarity** of a clustering is the total over all clusters:

$$\text{variability}(c) = \sum_{e \in c} \lVert e - \bar c \rVert^2 \qquad \text{dissimilarity}(C) = \sum_{c \in C} \text{variability}(c)$$

The sum is not divided by the cluster size, on purpose: a big, spread-out cluster should count as worse than a small, spread-out one.

Minimising dissimilarity alone has a useless answer: put every example in its own cluster, and the dissimilarity is 0. So we add a
**constraint**: a fixed number of clusters $k$, or a minimum distance between clusters. Finding the best clustering under such a
constraint is computationally hard, so practical algorithms are **greedy**: they make the locally best choice at each step and
accept a good, not necessarily optimal, answer.

## Agglomerative hierarchical clustering

1. Start with every example in its own cluster: $n$ clusters.
2. Find the two **closest** clusters and merge them: now $n - 1$ clusters.
3. Repeat until one cluster holds everything.

The record of merges forms a tree, the **dendrogram**. To get $k$ clusters, stop $k - 1$ merges before the end, or equivalently
"cut" the tree at the height where it has $k$ branches.

## What is the distance between two clusters? Linkage

Distances are defined between examples. Between *groups* we need a rule, the **linkage**:

| Linkage | Distance between clusters A and B | Tends to give |
|---|---|---|
| **single** | the **shortest** distance between a member of A and a member of B | long, chain-like clusters |
| **complete** | the **greatest** distance between members | compact, similar-diameter clusters |
| **average** | the **mean** of all pairwise distances | a compromise |

(scikit-learn's default, **Ward** linkage, merges the pair that increases the total variability least: the optimisation objective
above.)

## A worked example

Approximate road distances (km, rounded for the example) between five Luzon places:

|  | Manila | Quezon C. | Antipolo | Baguio | La Union |
|---|---|---|---|---|---|
| Manila | 0 | 12 | 25 | 245 | 270 |
| Quezon City | 12 | 0 | 18 | 240 | 265 |
| Antipolo | 25 | 18 | 0 | 255 | 280 |
| Baguio | 245 | 240 | 255 | 0 | 60 |
| La Union | 270 | 265 | 280 | 60 | 0 |

With **single linkage**:

1. Closest pair: Manila-Quezon City (12) → {Manila, QC}.
2. Next: {Manila, QC} to Antipolo = min(25, 18) = 18 → {Manila, QC, Antipolo}.
3. Next: Baguio-La Union (60) → {Baguio, La Union}.
4. Last: the two groups merge at min(245, 240, 255, 270, 265, 280) = 240.

Cutting before the last merge gives two clusters: Metro Manila and the north. The large jump in merge height (60 → 240) is the
dendrogram's way of saying "two clusters is natural here".

```python
from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.spatial.distance import squareform
Z = linkage(squareform(D), method="single")     # D: the 5×5 table as a NumPy array
dendrogram(Z, labels=names)
```

## Properties

- **Deterministic**: the same data always gives the same tree (except when distances tie).
- **Flexible**: any distance and any linkage can be used.
- You can choose the number of clusters **after** seeing the dendrogram.
- **Slow**: the basic algorithm needs all pairwise distances, at least $O(n^2)$ time and memory. That is fine for thousands of
  examples, but too slow for millions. The next lesson's k-means scales much better.
- Greedy merges are final: a bad early merge is never undone.

## Summary

- Clustering minimises dissimilarity (the sum of within-cluster squared distances) under a constraint such as a fixed k.
- Agglomerative clustering repeatedly merges the closest pair of clusters; the merges form a dendrogram.
- Linkage defines cluster distance: single (closest members), complete (farthest), average (mean); Ward minimises the variability increase.
- Cut the dendrogram where the merge height jumps. The method is deterministic but at least O(n²).
