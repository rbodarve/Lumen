---
id: w28-05-dbscan-core-border-noise
title: "DBSCAN step by step: core, border and noise points"
week: 28
order: 5
minutes: 45
objectives:
  - classify points as core, border or noise for a given radius and minimum count
  - translate the deck's 'at least 4 other points' into scikit-learn's min_samples, which counts the point itself
  - show that a border point between two clusters can join either one, depending on the order
  - explain why height and weight must be scaled before a single radius is drawn
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/6 - DBSCAN Algorithm/DBSCAN.pdf (height and weight example, nested clusters and k-means, counting close points, core points with at least 4 others, growing a cluster from core points, adding non-core points, outliers)"}
verified: false
---
# DBSCAN step by step: core, border and noise points

The DBSCAN deck builds the algorithm on a picture: height against weight for a group of people, two clusters that k-means would cut badly, and a few outliers. Week 24 covered choosing the radius with a k-distance plot. This lesson follows the deck's construction and fills in three details that change results in code.

## The algorithm in the deck's words

Two settings: a **radius** (scikit-learn: `eps`) and a **minimum count** (`min_samples`).

1. For every point, count the points within the radius.
2. A **core point** has at least the minimum count close to it.
3. Pick a core point that has no cluster yet and start a new cluster. Add every core point within the radius, then every core point within the radius of those, and so on.
4. Add the **non-core** points within the radius of the cluster's core points. They join the cluster, but they do not extend it.
5. Repeat from step 3 until every core point has a cluster.
6. Non-core points that are not close to any core point are **noise** (outliers).

The non-core points that join a cluster are usually called **border points**. The deck makes the key point: a non-core point is added to a cluster, but it is not used to extend the cluster any further. It is what stops a thin chain of points from merging two dense groups.

## Does a point count itself?

The deck defines a core point as one that is close to "at least 4 **other** points". scikit-learn's `min_samples` counts the point **itself**. Four points on the corners of a unit square, with `eps=1.5`: each one has 3 other points within reach. With `min_samples=4` all four are core points; with `min_samples=5` none is. So the deck's rule "4 others" is `min_samples=5` in scikit-learn.

Off-by-one differences like this matter when you reproduce a worked example, or when you move between libraries that count differently.

## A border point can go either way

A border point may lie within the radius of core points from two different clusters. The algorithm adds it to whichever cluster reaches it **first**, so the result depends on the order of the data.

A small example on a line: two dense groups, at 0 to 0.9 and at 2.7 to 3.6, with one point at 1.8 between them, `eps=0.95` and `min_samples=4`. The point at 1.8 has only 3 points within reach (itself and one from each group), so it is a border point of both groups. In the original order it joins the left group. Reverse the rows and it joins the right group. Core points and noise never change with the order; only border points can.

This is rarely a problem, but it means that two runs on shuffled data can differ slightly, and that border points are the least certain assignments. `model.core_sample_indices_` tells you which points are core.

## One radius for height and weight

A radius is a single distance in every direction. The deck draws circles on a plot of height (in inches, roughly 56 to 76) against weight (in pounds, roughly 150 to 171). A circle drawn in those units means "within r inches **or** r pounds", as if one inch were the same as one pound. If one feature has a much larger spread, it decides the clusters alone.

Standardise first, so that the radius means "this many standard deviations" on both axes. Then choose `eps` with a k-distance plot on the scaled data (week 24).

## Why DBSCAN, then?

The deck's case for DBSCAN is right:

- it finds clusters of **any shape**, including nested ones that k-means cuts with straight lines (week 25);
- it does not need the number of clusters;
- it marks outliers instead of forcing them into a cluster.

Its weak spot is clusters of **different density**: one radius cannot fit a tight group and a loose group at once. HDBSCAN, available as `sklearn.cluster.HDBSCAN`, varies the density threshold and handles that case.

```python
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

Xs = StandardScaler().fit_transform(X)            # height and weight on one scale
labels = DBSCAN(eps=0.3, min_samples=5).fit_predict(Xs)   # 5 = itself + 4 others
```
