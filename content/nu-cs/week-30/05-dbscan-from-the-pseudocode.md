---
id: w30-05-dbscan-from-the-pseudocode
title: "DBSCAN from the pseudocode: reachability, connectedness and varying density"
week: 30
order: 5
minutes: 45
objectives:
  - explain why direct density-reachability is asymmetric and density-connectedness is symmetric
  - implement DBSCAN from the lecture's pseudocode and match scikit-learn's clusters
  - point out where the slides disagree on 'at least' and 'more than' MinPts
  - show that no single eps separates clusters of different density, and name HDBSCAN as the fix
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/clustering_density.pdf (density-based clustering basics, density definition, core, border and outlier, density-reachability, DBSCAN example and pseudocode, sensitivity to parameters, determining eps and MinPts, when DBSCAN works and does not work well, take-away message)"}
verified: false
---
# DBSCAN from the pseudocode: reachability, connectedness and varying density

The paper's references include a university lecture on density-based clustering. Week 28 used the course deck to define core, border and noise points. The lecture adds the formal vocabulary (reachability and connectedness), gives pseudocode, and ends with the case where DBSCAN fails. This lesson turns the pseudocode into working code and then tests the failure case.

## Neighbourhoods and the two counts

The ε-neighbourhood of a point p is every point within distance ε of p, and the lecture's `regionQuery` returns it "including P". A point is core if its neighbourhood holds at least MinPts points. That matches scikit-learn, whose `min_samples` also counts the point itself.

One slide states the rule differently: a core point has "more than" MinPts points within ε. "More than" and "at least" differ exactly at the boundary, and the pseudocode settles it: a point is noise if its neighbourhood size is below MinPts, so MinPts itself is enough. When a definition and code disagree, the code is what ran.

## Reachability is one-way

- q is **directly density-reachable** from p if p is core and q lies in p's ε-neighbourhood.
- q is **density-reachable** from p if a chain p, p1, p2, …, q exists where each step is direct. Every point in the chain except possibly the last must be core.

Both relations are asymmetric. A border point q next to a core point p is reachable from p, but p is not reachable from q, because q is not core and cannot start a step. Reachability flows outwards from core points and stops at border points.

A cluster needs a symmetric relation, so the lecture uses **density-connectedness**: p and q are connected if both are density-reachable from some point o. A DBSCAN cluster is a maximal set of density-connected points. Border points join through their core neighbours; two border points never link clusters by themselves.

## The pseudocode

The lecture's algorithm, in words:

1. Visit each unvisited point P. Mark it visited and get its neighbourhood.
2. If the neighbourhood has fewer than MinPts points, mark P as noise for now.
3. Otherwise start a new cluster and expand it: add P, then go through the neighbourhood as a growing queue. Each unvisited neighbour is marked visited and queried; if it is core, its own neighbourhood joins the queue. Any neighbour not yet in a cluster joins this one.

Two details matter when you code it.

- **Noise is provisional.** A point marked noise in step 2 can later sit in a core point's neighbourhood. It was already visited, so it is not queried again, but the "not yet in a cluster" test adds it as a border point. Code that treats "noise" as final gets this wrong.
- **The queue grows while you walk it.** The pseudocode says "NeighborPts = NeighborPts joined with NeighborPts'" inside the loop over NeighborPts. In Python, use an index into a list that you append to, not a `for` loop over a fixed copy.

With those two details, the result matches scikit-learn's `DBSCAN` exactly for core and noise points. Border points that touch two clusters can differ, because they join whichever cluster reaches them first (week 28).

## When one ε cannot work

The lecture's last slides show its own example clustered with MinPts = 4 at ε = 9.92 and ε = 9.75: a tiny change in ε changes the result a lot, and neither value finds all the visible groups. The reason is varying density. A dense cluster needs a small ε to stay separate from a neighbour; a sparse cluster needs a large ε to hold together.

A simulation makes it concrete: two dense blobs (spread 0.3) centred at (0, 0) and (2, 0), and one sparse blob (spread 1.5) at (10, 0), 300 points each, drawn with `np.random.default_rng(0)`. With min_samples 5:

| eps | Clusters found | Noise |
|---|---|---|
| 0.2 | 9 | 31% |
| 0.3 | 11 | 16% |
| 0.5 | 2 | 6% |
| 0.8 | 2 | 1% |

Small ε shatters the sparse blob into fragments and noise; larger ε merges the two dense blobs. No value gives three clusters.

HDBSCAN, in scikit-learn since version 1.3, handles this case. It runs DBSCAN-like reasoning at all density levels at once and keeps the clusters that persist longest across levels. On the same data, `HDBSCAN(min_cluster_size=20)` finds the three blobs with about 1% noise. It replaces ε with a minimum cluster size, which is easier to choose. OPTICS is an older method with the same goal.

```python
import numpy as np

def dbscan(X, eps, min_pts):
    X = np.asarray(X, float)
    d = np.sqrt(((X[:, None] - X[None]) ** 2).sum(axis=2))
    nbrs = [np.flatnonzero(row <= eps) for row in d]       # includes the point itself
    labels = np.full(len(X), -1)
    visited = np.zeros(len(X), bool)
    c = -1
    for p in range(len(X)):
        if visited[p]:
            continue
        visited[p] = True
        if len(nbrs[p]) < min_pts:
            continue                                        # noise for now
        c += 1
        labels[p] = c
        queue = list(nbrs[p])
        i = 0
        while i < len(queue):                               # the queue grows as we walk it
            q = queue[i]; i += 1
            if not visited[q]:
                visited[q] = True
                if len(nbrs[q]) >= min_pts:
                    queue.extend(nbrs[q])
            if labels[q] == -1:
                labels[q] = c                               # earlier 'noise' can become border
    return labels
```
