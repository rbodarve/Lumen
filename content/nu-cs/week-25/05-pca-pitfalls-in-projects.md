---
id: w25-05-pca-pitfalls-in-projects
title: "PCA in project notebooks: ID columns, hidden factors and circular analysis"
week: 25
order: 5
minutes: 45
objectives:
  - keep ID columns and outcome variables out of the PCA input
  - recognise a hidden factor, such as game length, behind totals and per-minute rates
  - explain why k-means on all principal components equals k-means on the scaled data
  - explain why DBSCAN's default eps fails in many standardised dimensions
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/dota2.ipynb (player table of 15 match statistics plus hero_id, StandardScaler, PCA with a 99% cumulative variance rule)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/finalAnalysis.ipynb (PCA with an 80% rule on colour, rating, year and genre columns; k-means, Ward and DBSCAN; analyze_clusters by rating)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/imdbtempanalysis.ipynb (PCA on all numeric columns, component weights, biplot, correlations with rating, k-means on the full PCA result)"}
verified: false
---
# PCA in project notebooks: ID columns, hidden factors and circular analysis

Week 24 covered how PCA works. The final project notebooks show what goes wrong when it meets real, messy tables. Each problem below is easy to make and easy to miss, because the code runs and the plots look reasonable.

## 1. An ID is not a number

The Dota table has one row per player per match. It drops `match_id`, `is_radiant` and `player_slot` before scaling, but keeps **`hero_id`**. Hero ids are names written as numbers: hero 1 is not "closer" to hero 2 than to hero 100. After `StandardScaler`, PCA treats the id as a measurement and gives it a direction like any other column.

Drop it, or encode what a hero *is*. The notebook already downloaded `hero_stats.csv`, which holds each hero's attributes and roles. Joining those on `hero_id` turns the id into real features.

## 2. A hidden factor: how long the game lasted

The Dota features mix **per-minute rates** (`gold_per_min`, `xp_per_min`) with **totals** (`total_gold`, `total_xp`, `gold_spent`, `net_worth`, `last_hits`, `hero_damage`). A total is roughly a rate times the game's duration, and the duration was dropped from the table. So every total rises in long games, together. The first principal component then largely measures **game length**, not how well someone played.

Decide what the rows should be compared on. If skill or play style is the question, divide the totals by the duration, or keep only rates. Then PCA can find structure that is not just the clock.

The notebook's rule keeps enough components for **99%** of the variance. With strongly correlated columns, 99% still keeps nearly all of them and defeats the purpose. Rules of 80–95%, or the elbow of the scree plot, are more common. Its plot also starts the x-axis at 0, so the curve is shifted by one component against its "Number of PCA's" label.

## 3. Circular analysis: the outcome inside the features

`finalAnalysis` puts the IMDb **rating** into the PCA input, clusters the components, and then reports the mean rating per cluster. Clusters that differ in rating are then no discovery, because rating helped form them. `imdbtempanalysis` does the same with its bar chart of each feature's correlation with rating: `rating` is in the list and correlates 1.0 with itself.

If the question is "do posters with similar colours have similar ratings?", the rating must stay *out* of the features. Cluster on image features only, then compare ratings across clusters.

## 4. Full PCA changes nothing for k-means

`imdbtempanalysis` runs `KMeans(n_clusters=3).fit_predict(pca_result)` on **all** components. PCA without dropping components is only a shift and a rotation: every distance between points stays the same. k-means depends on distances only, so the clusters equal those from k-means on the scaled data, apart from random initialisation. PCA helps clustering only when you **drop** components, to remove noise or to make plotting possible. `finalAnalysis` does that in its comparison plot (the components up to 80%), but its `analyze_clusters` then clusters all components again, so the two analyses use different inputs.

## 5. Default eps in many dimensions

`finalAnalysis` runs `DBSCAN(eps=0.5, min_samples=5)`, in its comparison plot and again in `analyze_clusters`, on standardised data
with many columns (`imdbtempanalysis` uses only k-means). In d standardised dimensions, typical distances between points grow roughly like $\sqrt{d}$, so with tens of columns, almost no point has five neighbours within 0.5. The result is nearly all noise (label −1). Choose eps from a k-distance plot on the actual input (week 24).

## 6. Words that matter in a report

- `pca.components_` are unit-length **weights** (directions). Multiplied by the square root of the explained variance, they become **loadings**, which are correlations on standardised data. `imdbtempanalysis` labels raw weights as loadings. Within one component the ranking is the same, but the sizes are not correlations.
- A **biplot** shows the points *and* the feature directions as arrows in the same plot. A scatter of the first two component scores with titles written on it is a score plot.
- `fcluster` numbers its clusters from 1, k-means from 0. This is harmless, but it matters when you compare label columns directly (lesson 02: compare partitions, not ids).
