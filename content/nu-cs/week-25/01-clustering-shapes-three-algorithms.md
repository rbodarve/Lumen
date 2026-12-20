---
id: w25-01-clustering-shapes-three-algorithms
title: "Clustering shapes: k-means, agglomerative linkages and DBSCAN"
week: 25
order: 1
minutes: 45
objectives:
  - predict which of k-means, agglomerative clustering and DBSCAN suits compact blobs, rings, spirals and chains
  - explain single, complete, average and Ward linkage, and which shapes each one favours
  - compute the Ward merge cost of two clusters
  - audit a clustering exam notebook for repeated restarts, a missing import and a search that stops at the first match
sources:
  - {id: nu-ccadmacl, scope: "Activities/Midterm.ipynb (nine labelled shape datasets: face, chrome, lines, supernova, network, spirals, densedisk, rings, 3D chainlink; parts A-D: k-means, agglomerative, DBSCAN, side-by-side comparison)"}
verified: false
---
# Clustering shapes: k-means, agglomerative linkages and DBSCAN

The Advanced ML midterm gives nine small datasets with known groups: face, chrome, lines, supernova, network, spirals, densedisk, rings, and a 3-D chainlink of two interlocked rings. Each point has x, y (and z for chainlink) and a `color` column that holds the true group. The task: drop `color`, cluster each dataset with k-means, agglomerative clustering and DBSCAN, and plot every result next to the truth.

Benchmarks like these exist because each algorithm carries an assumption about what a cluster *is*. The shapes are chosen to break those assumptions one at a time.

## What each algorithm assumes

| Algorithm | A cluster is... | Good at | Fails on |
|---|---|---|---|
| k-means | points closest to one centre | round blobs of similar size | rings, spirals, chains, very unequal sizes |
| Agglomerative (Ward) | a merge that adds the least variance | compact blobs, like k-means | the same shapes as k-means |
| Agglomerative (single) | points linked by a chain of near neighbours | spirals, rings, long lines | noise points that bridge two groups |
| DBSCAN | a dense region | odd shapes, outliers | groups of very different density |

k-means draws straight boundaries: each centre owns the region of points closer to it than to any other centre, a **Voronoi cell**. Two concentric rings cannot be separated by straight boundaries, so k-means cuts both rings into wedges. That failure is a property of the model. More restarts or a better k cannot fix it.

## Agglomerative clustering and linkage

Agglomerative clustering starts with every point as its own cluster and repeatedly merges the two *closest* clusters until k remain. The **linkage** defines the distance between two clusters:

- **single**: the closest pair of points, one from each cluster. It follows chains, so it can trace a spiral arm or a ring. One stray point between two groups can join them.
- **complete**: the farthest pair. It prefers compact, similar-diameter groups.
- **average**: the mean distance over all pairs, between the two.
- **Ward**: the increase in total within-cluster squared error caused by the merge. For clusters A and B with sizes $n_A, n_B$ and means $\mu_A, \mu_B$:

$$\Delta = \frac{n_A n_B}{n_A + n_B} \, \lVert \mu_A - \mu_B \rVert^2.$$

Ward optimises the same quantity as k-means, inertia, one greedy merge at a time. scikit-learn's `AgglomerativeClustering` uses Ward by default. That explains why the midterm's agglomerative results look much like its k-means results: the default linkage shares k-means' assumption. To see agglomerative clustering at its best on rings and spirals, pass `linkage="single"`.

## DBSCAN on the same shapes

DBSCAN (week 24) needs no k and follows dense regions of any shape. It struggles when groups differ in density, which a dataset named densedisk is probably built to test. Picture a dense core inside a sparse disc: an eps small enough for the core turns the sparse part into noise, and an eps large enough for the sparse part merges everything.

## Auditing the notebook

**Restarts on top of restarts.** `find_best_kmeans` fits 50 separate `KMeans` models and keeps the one with the lowest inertia. Keeping the lowest inertia is right. But `KMeans(n_init=...)` already does exactly this inside one call, and the notebook's own unused `cluster_dataset` function sets `n_init=50`. Use one mechanism: `KMeans(n_clusters=k, n_init=50, random_state=0)`.

**The cluster count comes from the answer.** Every k is set from the number of colours. In an exam that compares algorithms with the truth, that is fair, but say so. With real data there is no `color` column, and choosing k is part of the problem (week 24, lesson 04). The targets are not even consistent: face gets 3 clusters for k-means and agglomerative but 4 for DBSCAN.

**A cell that cannot run from a fresh start.** The DBSCAN search calls `pairwise_distances`, which this notebook never imports. It only works in a kernel where some other notebook imported it.

**A search that stops at the first match.** The search tries eps and min_samples values and **breaks at the first pair that gives the target number of clusters**. Three problems follow:

1. The right *number* of clusters does not mean the right clusters. Two wrong groups and a lot of noise also count as "2".
2. The noise share is never checked, so a run that labels half the points −1 can win.
3. If no pair gives the target count, `best_dbscan` stays `None`, and the next line crashes.

The search also builds the full n × n distance matrix just to pick an upper bound for eps, and it tries up to n/10 values of min_samples for each eps.

**Judged by eye.** Part D plots everything side by side, which is a good habit, but it gives no number. Lesson 02 scores a clustering against the true labels, so that "looks right" becomes a measurement.

## What to remember

The data's shape decides the algorithm. Look at the data first, choose the algorithm whose idea of a cluster matches it, and only then tune parameters.
