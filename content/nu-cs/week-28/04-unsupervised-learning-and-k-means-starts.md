---
id: w28-04-unsupervised-learning-and-k-means-starts
title: "Unsupervised learning and k-means: categories, restarts and the missing loop"
week: 28
order: 4
minutes: 45
objectives:
  - say what clustering can and cannot do without labels, and correct the claim that clustering reduces dimensions
  - turn a table of categories into numbers that k-means can use, or name a method made for categories
  - complete the k-means steps with the repeat-until-stable loop
  - explain why k-means needs good starting centres and several restarts
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/3 - Introduction to Unsupervised Learning/Unsupervised Learning_2025-03-20.pdf (definition, supervised versus unsupervised, human features and Iris tables without labels, clustering, why clustering is important, types, applications)"}
  - {id: nu-ccadmacl, scope: "Course Materials/4 - K-Means Algorithm/K-Means.pdf (steps 1 to 5, choosing K with the elbow method and WCSS)"}
verified: false
---
# Unsupervised learning and k-means: categories, restarts and the missing loop

Two short decks open the course's unsupervised part. Weeks 24 and 25 already used k-means, the elbow and the silhouette. This lesson reads the decks for what they get right, fixes three statements, and adds the one practical detail they leave out: where the centres start.

## What unsupervised learning can do

Without labels there is no right answer to learn. A clustering method finds groups that are **similar under a distance you chose**. The deck's example with three groups (with wings, two legs, four legs) shows the idea and its limit: the same animals could just as well be grouped by size, diet or colour. Which grouping you get depends on the features and the distance, not on the data alone.

The deck also says that clustering "can help in dimensionality reduction", because "irrelevant clusters can be identified easier and removed". That mixes up rows and columns. Clustering groups **rows** (customers, posters). Dimensionality reduction shrinks the number of **columns** (PCA, week 24). There is a method that clusters columns, `FeatureAgglomeration` in scikit-learn, which merges similar features; that is the legitimate version of the idea.

## A table of categories

The deck's "human features" table has height (tall, average, short), body type (chubby, slim, petite), eye colour and skin complexion. k-means computes means and Euclidean distances, so it needs numbers. There are three honest options:

1. **Ordinal codes** for ordered categories: short = 0, average = 1, tall = 2. Distances then mean something.
2. **One-hot columns** for unordered categories: eye colour becomes `eye_blue`, `eye_brown`, `eye_green`. Mind the weights: each category adds a column, so a feature with many categories counts more (week 26 lesson 05).
3. **A method built for categories**: k-modes uses the most common value instead of the mean and counts mismatches instead of distances. It is not in scikit-learn, but the idea is simple to implement.

Coding "blue = 0, brown = 1, green = 2" and running k-means is the mistake to avoid: it claims that blue is closer to brown than to green.

## The k-means steps, completed

The deck lists five steps: choose K, pick K random points as centres, measure distances, assign each point to its nearest centre, and compute each cluster's mean. Then it moves on to choosing K. The algorithm is not finished there. Step 6 is **repeat steps 3 to 5 until no point changes cluster**. One round of assign-and-average rarely gives the final answer; the loop is what makes the WCSS go down.

Each round can only lower the WCSS or keep it the same, so the loop always stops. It stops at a **local** minimum, which depends on where the centres started.

## Where the centres start

The deck picks K random data points as starting centres. That can go badly. Take four round groups, `make_blobs(n_samples=300, centers=4, cluster_std=0.6, random_state=0)`, and run `KMeans(4, init="random", n_init=1, random_state=s)` for s = 0 to 29. In 8 of the 30 runs, the final WCSS is more than 1.5 times the best one: two centres started in one group and stayed there, so another two groups were forced to share a centre.

Two fixes, both built into scikit-learn:

- **k-means++** chooses each new starting centre with probability proportional to its squared distance from the centres already chosen, so the starts spread out. With `init="k-means++"` and the same 30 seeds, none went bad. The exact count depends on the data: 200 tighter points give 13 bad runs, 400 points give 6.
- **Restarts**: `n_init` runs k-means several times and keeps the run with the lowest WCSS.

`KMeans` uses `init="k-means++"` by default. Note that its default `n_init="auto"` means **one** run when k-means++ is used. For small data, ask for more: `KMeans(4, n_init=10, random_state=0)`. Restarts are cheap insurance.

## The elbow, briefly

The WCSS always falls as K grows, down to 0 when every point is its own cluster. So you cannot pick the K with the lowest WCSS. The elbow method looks for the K where the curve stops falling steeply. It is a rough guide (week 24); the silhouette and, above all, whether the clusters are useful for the task are the stronger tests.
