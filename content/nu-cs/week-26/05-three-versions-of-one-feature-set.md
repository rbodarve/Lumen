---
id: w26-05-three-versions-of-one-feature-set
title: "Three versions of one feature set: one-hot columns, weights and model choice"
week: 26
order: 5
minutes: 55
objectives:
  - compute the value a standardised binary column takes for a rare category, and explain why rare one-hot columns then dominate distances
  - decide on purpose how much weight each block of features gets in a clustering
  - explain why the best silhouette across methods is a weak way to choose a clustering, and score DBSCAN without its noise
  - find two silent Python faults, a trailing comma and a broad except, in a long-running loop
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/finalRGBW_MY.ipynb (RGBW means plus rating and year, PCA with an 80% rule, five clustering methods, analyze_clusters with silhouette and Davies-Bouldin)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/finalRGBW_MYG.ipynb (genres parsed from text, one-hot genre_ columns added before StandardScaler and PCA)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/finalRGBW_MYGRevised.ipynb (alarm helpers, PCA on non-genre columns, unscaled genre columns appended, best model by silhouette, joblib dumps)"}
verified: false
---
# Three versions of one feature set: one-hot columns, weights and model choice

The final folder holds three notebooks with nearly the same code: `MY` (colour means plus rating and year), `MYG` (plus genres) and `MYGRevised`. Reading them in order shows how a project's feature set changed, and what each change did to the clustering. Week 25, lesson 05 already covered the biggest issue: rating and year are inside the features, so the clusters cannot be "tested" against them afterwards. This lesson covers what the genre columns added.

## 1. Standardising a rare one-hot column

`MYG` turns each genre into a 0/1 column, `genre_Drama`, `genre_Western` and so on, and then runs `StandardScaler` on all columns before PCA.

Standardising a binary column with share p of ones maps each 1 to

$$\frac{1 - p}{\sqrt{p(1 - p)}} = \sqrt{\frac{1 - p}{p}}.$$

| share of shows with the genre | value of a 1 after scaling |
|---|---|
| 50% | 1.0 |
| 10% | 3.0 |
| 1% | 9.95 |

The values come from running `StandardScaler` on such columns. A show in a genre that 1% of shows have sits almost 10 units away from everyone else on that axis. The colour features rarely move more than 2 or 3 units. So distances, PCA directions and clusters are driven by the **rarest** genres, which is the opposite of what anyone wants.

The notebook has commented-out code that scales genre columns by 0.1. That was the right instinct: decide the weight of each block of features on purpose.

## 2. Revised: unscaled one-hots next to components

`MYGRevised` changes the plan. PCA runs only on the non-genre columns, and the raw 0/1 genre columns are appended to the kept components. The clustering then runs on that combined table.

Now the weight is set by accident in another way. A component's variance equals its eigenvalue, for example about 3 for a first component that sums up four colour columns. A 0/1 column with share p has variance p(1 − p), at most 0.25. So genres now count for little, except that a show with several genres moves further than a show with one.

There is no correct weight in general. What matters is that you choose it and report it:

```python
X = np.hstack([pcs, genre_weight * onehot])   # genre_weight chosen and reported
```

Then try two or three values of `genre_weight` and show how the clusters change.

## 3. "Best" by silhouette

All three notebooks score k-means, Ward, DBSCAN, Gaussian mixtures and BIRCH for k = 2 to 6 by silhouette and Davies-Bouldin, and `MYGRevised` keeps the model with the highest silhouette. Three problems:

1. **Silhouette favours compact, round, well-separated groups.** It often picks k = 2 on data with no real cluster structure, because splitting a single blob in half gives a moderate score. It cannot tell you that the data have no clusters at all.
2. **Different methods, one ruler.** Silhouette uses Euclidean distances to all points. That suits k-means more than a density method, so the comparison is tilted before it starts.
3. **DBSCAN's noise is scored as a cluster.** `silhouette_score(X, labels)` with labels containing −1 treats all noise points as one cluster. Score the clustered points only, and report the noise share next to it.

A better question is not "which score is highest" but "which clustering is stable and useful". Week 25 lesson 02 showed external scores; stability under a new random sample is another check.

## 4. Two faults that never raise

**A trailing comma.** In `MYGRevised`:

```python
show_data['content_rating'] = row['content_rating'].iloc[0] if ... else '',
```

The comma at the end makes the right side a tuple, so the value becomes `('TV-14',)` instead of `'TV-14'`. Python raises no error. The field is not used later, which is the only reason nothing broke.

**A broad except with an alarm.** The loop over 50 000 images is wrapped in `try: ... except Exception: alarm(120)`. With `ignoreAlarm = True` the alarm returns at once, so every failure is skipped in silence and the run finishes with fewer rows than requested. Count the failures, keep the first few error messages, and print both at the end.

## 5. Versions as files

`get_random_images` defaults to 5000, 2000 and 1000 images in the three notebooks, and `MYGRevised` calls it with 50 000. No seed is set. So the three versions differ in their code and also in their data, and their results cannot be compared. The alarm helpers import `winsound`, which exists only on Windows, so the analysis no longer runs on Linux or macOS.

Use git for versions instead of `_MY`, `_MYG`, `_Revised` file names. One notebook, one seed, one sample size in a config cell, and each change as a commit with a message that says why.
