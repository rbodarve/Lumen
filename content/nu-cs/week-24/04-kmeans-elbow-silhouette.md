---
id: w24-04-kmeans-elbow-silhouette
title: "k-means, the elbow method and the silhouette score"
week: 24
order: 4
minutes: 40
objectives:
  - run Lloyd's k-means algorithm and compute its inertia (WCSS)
  - choose k with the elbow plot and with the silhouette score, and say what each measures
  - catch a concat that stacks rows instead of columns and a fillna that hides it
  - explain why row-wise normalize is the wrong scaling for map coordinates
sources:
  - {id: nu-ccadmacl, scope: "Activities/3.ipynb (Exercise 3: California housing longitude and latitude, KMeans with 3 clusters, elbow method on WCSS, silhouette method for k = 2 to 10)"}
verified: false
---
# k-means, the elbow method and the silhouette score

Week 7 introduced k-means. Exercise 3 uses it on a map: the longitude and latitude of 20,640 California block groups, coloured by median house value. The questions are how many clusters to use and whether the clusters mean anything.

## Lloyd's algorithm in four lines

1. Choose k starting centroids. `init="k-means++"` spreads them out: each new one is picked with probability proportional to its squared distance from the nearest centroid already chosen.
2. Assign every point to its nearest centroid.
3. Move every centroid to the mean of its points.
4. Repeat steps 2 and 3 until the assignments stop changing.

Each step lowers the **inertia**, also called WCSS (within-cluster sum of squares): the sum of squared distances from points to their centroids. The result depends on the start, so scikit-learn runs `n_init` starts and keeps the one with the lowest inertia.

## Choosing k

**Elbow method.** Plot inertia against k. Inertia always falls as k grows: with k = n it is zero. Look for the *elbow*, where adding a cluster stops buying much. Often there is no clear elbow. Then the plot only rules out the extremes.

**Silhouette score.** For point $i$, let $a(i)$ be its mean distance to the other points in its own cluster. Let $b(i)$ be its mean distance to the points of the nearest *other* cluster. Then

$$s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}.$$

$s(i)$ is near 1 when the point sits well inside its cluster, near 0 on a border, and negative when it is probably in the wrong cluster. The silhouette score is the mean of $s(i)$, and you pick the k with the highest score. It needs at least two clusters, which is why the notebook's loop starts at k = 2. On 20,640 points it costs about $n^2$ distance computations, so use `silhouette_score(..., sample_size=5000)` on large data.

The two methods answer different questions: the elbow asks how much compactness one more cluster buys, and the silhouette asks how well separated the clusters are. When they disagree, report both.

## Audit 1: a concat that doubled the data

The notebook builds its table with `pd.concat([features, target])`. Without `axis=1`, `concat` stacks the frames **vertically**:

- 20,640 rows with longitude and latitude and a missing house value, then
- 20,640 rows with a house value and missing coordinates.

The next cell fills the missing coordinates with their means. The error goes away, but the table now holds 41,280 rows, and half of them are the *same fake point* at the average location. After a random split, about half of the training set is that one point, and k-means must spend a centroid on it. The fix is `pd.concat([features, target], axis=1)`, which gives 20,640 rows with no missing values at all.

The lesson is general: when a fill or a drop is needed right after a merge or concat that should have been clean, check the shape before you fix the symptom.

## Audit 2: normalize works on rows

`preprocessing.normalize` scales each **row** to length 1. For a point (latitude 37, longitude −122), the result is a direction from the point (0, 0) in the Atlantic Ocean off Africa. All of California lies in a narrow band of directions, so the normalised points crowd together and k-means clusters by angle, not by place.

Scaling is meant to work on **columns**: `StandardScaler` gives every feature mean 0 and standard deviation 1. For longitude and latitude, which share a unit (degrees), no scaling is also reasonable. One degree of longitude is about 0.8 of a degree of latitude at California's latitude, a small distortion.

## Do the clusters mean anything?

k-means draws boundaries in space only. It never saw the house values, so a cluster is a region, not a price band. Colour the clusters by median house value afterwards and judge whether the regions are useful. Expect the large coastal metro areas to fall in different clusters from the Central Valley. That is a description of the data, not a prediction.
