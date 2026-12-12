---
id: w07-04-k-means
title: "k-means clustering: the algorithm, its pitfalls, and choosing k"
week: 7
order: 4
minutes: 45
objectives:
  - run the k-means algorithm step by step and state its cost per iteration
  - explain why the result depends on the initial centroids, and how restarts and k-means++ help
  - choose k with the elbow of the dissimilarity curve and with domain sense
  - recognise when k-means fits badly (unscaled features, non-round clusters)
sources:
  - {id: nu-ccmaclrl, scope: "2 - kNN/MIT Slides/Clustering.pdf (6.0002 lecture 12: k-means algorithm, an example, issues with k-means, choosing k, unlucky initial centroids, mitigating dependence on initial centroids)"}
verified: false
---
# k-means clustering: the algorithm, its pitfalls, and choosing k

Hierarchical clustering builds a whole tree at $O(n^2)$ cost. When you already know roughly how many clusters you want, **k-means**
is much faster. It is the most widely used clustering algorithm.

## The algorithm

```
 choose k examples at random as the initial centroids
 repeat:
     assignment step: put every example in the cluster of its nearest centroid
     update step:     move each centroid to the mean of its cluster's examples
 until the centroids stop changing
```

```python
import numpy as np

def kmeans(X, k, seed=0, max_iter=100):
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), size=k, replace=False)]          # initial centroids
    for _ in range(max_iter):
        d = ((X[:, None, :] - C[None, :, :]) ** 2).sum(-1)     # (n, k) squared distances
        labels = d.argmin(axis=1)                              # assignment
        new_C = np.array([X[labels == j].mean(axis=0) for j in range(k)])   # update
        if np.allclose(new_C, C):
            break
        C = new_C
    return labels, C
```

(This version assumes that no cluster becomes empty. Library versions handle that case.)

**Cost per iteration**: every one of $n$ examples is compared with every one of $k$ centroids in $d$ dimensions, so $O(k\,n\,d)$.
That is linear in $n$, unlike hierarchical clustering. k-means usually converges in a few dozen iterations.

**Why it stops**: each step lowers (or keeps) the dissimilarity of lesson 3. Assigning each point to its nearest centroid cannot
increase it, and the mean is the point that minimises the squared distances to a cluster's members. There are finitely many
possible assignments, so the loop must end.

## Pitfall 1: the result depends on the start

k-means finds a **local** minimum. Unlucky initial centroids can converge to a poor clustering. For example, two centroids can start
inside the same true cluster, which then gets split while two other true clusters get merged.

Fixes:

- **Restart several times** with different random starts, and keep the result with the lowest dissimilarity. scikit-learn's
  `n_init` does this.
- **k-means++ initialisation** (scikit-learn's default) spreads the initial centroids out. Each new one is chosen with probability
  proportional to its squared distance from the centroids chosen so far.

```python
from sklearn.cluster import KMeans
km = KMeans(n_clusters=3, n_init=10, random_state=0).fit(X)
km.labels_, km.cluster_centers_, km.inertia_     # inertia_ = dissimilarity (sum of squared distances)
km.predict(X_new)                                # nearest centroid for new points
```

## Pitfall 2: choosing k

k-means needs k in advance. Dissimilarity (scikit-learn calls it **inertia**) always falls as k grows: at k = n it is 0. So you cannot
simply pick the k with the lowest inertia. Instead:

- **Elbow method**: plot inertia against k. Look for the "elbow" where adding clusters stops helping much.
- **Domain sense**: a shop may want exactly 4 customer segments because it runs 4 campaigns.
- **Run hierarchical clustering on a sample**, read the dendrogram, then run k-means on all the data with that k (the lecture's
  suggestion).

## Pitfall 3: the shape and scale of clusters

k-means assigns each point to the nearest centroid. That implicitly assumes clusters that are **round** and of **similar size** in
the feature space:

- **Scale the features first** (week 4). Income in pesos (tens of thousands) would swamp age in years, and the clusters would be
  slices of income only.
- Elongated, curved or nested clusters (two moons, a ring around a blob) are split wrongly. Other methods (DBSCAN, hierarchical with
  single linkage) handle such shapes.
- Outliers pull centroids towards them, because the mean is sensitive to extreme values.

## Clusters still need interpretation

The algorithm returns numbers 0 … k−1, not names. Look at each cluster's centroid and a few of its members to understand it
("young, frequent, low spend"). Clustering is an exploration tool. Its output is a hypothesis to check, not a fact.

## Summary

- k-means alternates assignment (nearest centroid) and update (cluster mean) until the centroids stop moving; each iteration costs O(k·n·d).
- It converges to a local minimum of dissimilarity; use several restarts (`n_init`) and k-means++ initialisation.
- Inertia always falls with k: choose k with the elbow, domain needs, or a dendrogram on a sample.
- Scale features; expect trouble with non-round clusters and outliers. Interpret clusters through their centroids.
