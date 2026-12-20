---
id: w27-04-the-superfinal-pipeline
title: "The superfinal pipeline: names, memory and matching labels"
week: 27
order: 4
minutes: 55
objectives:
  - replace string matching on method names with one mapping, so a typo fails loudly instead of choosing a fallback
  - estimate the memory of Ward linkage before running it, and pick a method that fits
  - use the same class labels for every external score
  - define what a saved model file must contain for another program to use it
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/superfinal.ipynb (create_dataset with 50000 images, perform_pca_analysis with scaler.pkl and pca_model.pkl, print_feature_loadings, analyze_clusters for five methods with best_model by silhouette, apply_best_clustering, calculate_purity_score, validate_clustering_against_genres, save_combined_data)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/upload_new2/superfinal.ipynb (the same notebook; save_combined_data also writes the colour means, rating and year)"}
verified: false
---
# The superfinal pipeline: names, memory and matching labels

`superfinal.ipynb` is the version behind the final paper (week 26, lesson 06). It reads 50 000 posters, runs PCA on six features, compares five clustering methods, keeps the one with the best silhouette, scores it against genre, and saves models for a desktop app. Weeks 25 and 26 covered the features and the choice by silhouette. This lesson covers four engineering faults. Each one produced a result that looks fine.

## 1. A name that does not match

`analyze_clusters` stores the winner's name. For k-means it writes `best_method = "K-Means"`, with a capital M. `apply_best_clustering` then dispatches on the name:

```python
if best_method.startswith('K-means'):      # lower-case m
    labels = best_model.predict(features)
...
else:
    labels = KMeans(n_clusters=2, random_state=42).fit_predict(features)
```

`"K-Means".startswith("K-means")` is False. So when k-means wins, the code skips the saved model, falls through every branch, and fits a **new** k-means with k = 2 in the `else` branch. In the paper's run, the winner happened to be k-means with k = 2 and the same random state, so the labels came out the same. If k = 3 had won, the notebook would have reported k = 3 in its table and used k = 2 everywhere after, with no error.

Two habits prevent this:

1. Do not dispatch on free text. Keep the winner as the fitted object, or as a key into one dictionary that is used both to store and to look up.
2. Never put a silent fallback in an `else`. If no branch matches, raise an error that names the value.

```python
LABELLERS = {
    "kmeans": lambda m, X: m.predict(X),
    "gmm":    lambda m, X: m.predict(X),
    "birch":  lambda m, X: m.predict(X),
}
labels = LABELLERS[best_key](best_model, X)   # KeyError names an unknown key
```

## 2. Ward linkage on 50 000 rows

SciPy's `linkage(X, method="ward")` first computes the distance between every pair of rows. It stores them as a condensed matrix of n(n − 1)/2 numbers. For n = 50 000 that is about 1.25 billion 8-byte numbers, so roughly **10 GB** of memory, before the merging starts. The notebook calls it inside the loop over k = 2 to 6, so it builds the same tree five times. Then the plotting function builds it once more.

Two fixes:

- Build the tree **once**, then cut it at each k: `Z = linkage(X, "ward")`, then `fcluster(Z, k, criterion="maxclust")` for each k.
- On large data, estimate before you run: `n * (n - 1) / 2 * 8 / 1e9` GB. If it does not fit, cluster a random sample of a few thousand rows, or use a method that scales, such as k-means or BIRCH.

## 3. Two scores, two different labels

`validate_clustering_against_genres` computes three external scores. NMI and ARI need one genre per show, so the code takes `genres_df.idxmax(axis=1)`. As week 26 lesson 04 showed, that gives the **alphabetically first** genre a show has. Purity uses all the genres: for each cluster it counts how many shows carry its most common genre, and a show with three genres can count for any of them.

So the paper's Table III compares NMI and ARI on one definition of "genre" with purity on another. Purity on multi-label data also has a higher baseline, because a show counts if *any* of its genres matches. Choose one target and compute every score on it. If shows really have several genres, say so and use scores made for that case, or score each genre separately.

DBSCAN gets a different kind of unfair treatment. It is only scored when it labels **no** point as noise (`-1 not in labels`). On real data DBSCAN almost always marks some noise, so it never enters the comparison. Score it on the clustered points and report the noise share (week 26 lesson 05).

## 4. What a saved model needs

The notebook saves `scaler.pkl`, `pca_model.pkl` and `best_cluster_model.pkl` as three files, and a desktop app loads them (lesson 05). Three files can drift apart. The app also needs facts that are in none of them: the column order of the six inputs, how many components to keep, and how the colour features were computed.

The simplest contract is one scikit-learn `Pipeline`, saved once:

```python
from sklearn.pipeline import make_pipeline
pipe = make_pipeline(StandardScaler(), PCA(n_components=3), KMeans(2, random_state=42))
pipe.fit(X[COLUMNS])
joblib.dump({"pipeline": pipe, "columns": COLUMNS, "sklearn": sklearn.__version__}, "model.joblib")
```

Then the app calls `pipe.predict` on a table with the same columns, and nothing can drift. The version matters too: a pickle from one scikit-learn version may not load in another.

The two copies of the notebook show what happens without such a contract. The copy in `upload_new2` differs in one function only: `save_combined_data` also writes the colour means, rating and year, because the app needed those columns. The contract was found by trial and error.

A last detail: `print_feature_loadings` prints `pca.components_` and calls them loadings. That is why the paper's Table II has columns of length 1 (week 26 lesson 06).
