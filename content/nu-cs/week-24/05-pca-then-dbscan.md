---
id: w24-05-pca-then-dbscan
title: "PCA, then DBSCAN: explained variance, loadings and density clusters"
week: 24
order: 5
minutes: 50
objectives:
  - read explained variance ratios and a scree plot, and choose the number of components from the cumulative ratio
  - compute and interpret PCA loadings
  - explain DBSCAN's core, border and noise points and its two parameters
  - read eps from a k-distance plot whose k matches min_samples
sources:
  - {id: nu-ccadmacl, scope: "Activities/Copy_of_PCA_Credit_Card_Fraud_Detection.ipynb (credit card fraud data: 30 features, standardise, PCA with 10 components, scree plot, loadings, k-means on the components)"}
  - {id: nu-ccadmacl, scope: "Activities/4.ipynb (Exercise 4: credit card customers, StandardScaler then normalize, PCA to 2 components, DBSCAN default and tuned, k-distance plot, cluster count, noise count, silhouette)"}
verified: false
---
# PCA, then DBSCAN: explained variance, loadings and density clusters

Two notebooks use the same chain: scale the data, reduce it with PCA, then cluster. One works on credit card *transactions* (the fraud data), the other on credit card *customers*. Both files are called `creditcard.csv`, but they are different datasets: the customer file has a `CUST_ID` column and no fraud label.

## PCA in one paragraph

PCA finds orthogonal directions, the **principal components**, ordered by how much of the data's variance they capture. Projecting onto the first few keeps as much variance as possible in fewer columns. PCA is driven by variance, so standardise first. Otherwise the column with the largest units becomes the first component, as with the variance threshold in lesson 03.

## Explained variance and the scree plot

`pca.explained_variance_ratio_` gives each component's share of the total variance. The fraud notebook prints ten of them with ten copied lines. One line does the job and answers the real question, how many components you need:

```python
import numpy as np
ratios = PCA().fit(X_scaled).explained_variance_ratio_
k = int(np.argmax(np.cumsum(ratios) >= 0.90)) + 1   # components for 90% of the variance
```

A scree plot is the bar chart of the ratios. A steep drop followed by a flat tail means a few components carry the structure. A flat plot means PCA cannot compress the data much.

The fraud data is a case of the flat plot. According to the dataset's public description, its columns V1 to V28 are already the principal components of hidden original features, published that way to protect privacy. Only Time and Amount are raw. Principal components are uncorrelated, so after standardising, 28 of the 30 columns are uncorrelated with each other and have variance 1. PCA has almost nothing left to find. The notebook's saved output shows it: PC1 explains 6.5% and PC2 5.6%, because Time and
Amount correlate with some of the V columns, and every later component explains exactly 1/30 = 3.33%. The scree plot is flat after two
bars. Keeping 10 components keeps 38.8% of the variance and discards 61%.

## Loadings

A component is a weighted sum of the original features. The notebook computes

$$\text{loadings} = \text{components}^\top \times \sqrt{\text{explained variance}},$$

and on standardised data each entry is the **correlation** between a feature and a component. Sort a column by absolute value to see which features drive that component. A feature with loading 0.9 on PC1 is almost the same thing as PC1. The notebook sorts by signed value (`sort_values(ascending=False)`), which hides strong negative loadings. Sort by `.abs()`.

## Clustering does not find fraud by itself

The fraud notebook then runs k-means with three clusters on the components. Frauds are about 0.17% of the transactions. Nothing makes k-means put them in their own cluster: k-means rewards compact groups, and a few hundred frauds hardly move the inertia. The `Class` column that the notebook set aside is the way to check: `pd.crosstab(labels, y)` shows whether any cluster is rich in fraud. Detecting rare events needs supervised learning or an anomaly method, judged by precision and recall on the rare class (week 6).

## DBSCAN

DBSCAN groups points that sit in dense regions. It has two parameters:

- **eps**: the neighbourhood radius;
- **min_samples**: how many points, the point itself included, a neighbourhood must hold.

A **core point** has at least min_samples points within eps. A **border point** is within eps of a core point but is not core itself. Every other point is **noise** and gets label −1. Clusters grow by joining core points that are within eps of each other, plus their border points. DBSCAN finds the number of clusters itself, handles odd shapes and labels outliers. It struggles when clusters have different densities, because one eps must fit them all.

The defaults, eps 0.5 and min_samples 5, rarely suit your scale. The notebook's first run with defaults shows that.

## Choosing eps with a k-distance plot

For each point, find the distance to its k-th nearest neighbour, sort these distances and plot them. Points inside clusters have small distances. The curve bends upward where noise begins, and that bend is a good eps. **k must match min_samples.** With scikit-learn, `NearestNeighbors(n_neighbors=k).kneighbors(X)` on the training data returns each point as its own first neighbour, so column k − 1 is the distance that min_samples = k counts.

The notebook draws the plot with k = 100, reads eps = 0.137, and then trains with min_samples = 205. The 205th neighbour is farther away than the 100th, so that eps is too small for 205 and more points become noise. Draw the plot with the k you train with.

## Smaller faults in the DBSCAN notebook

- `X.info()` runs before `X` is loaded. It works only in a kernel where `X` already exists, so the notebook fails from a fresh start.
- `fillna(method="ffill")` copies the previous customer's value into a gap. Row order is arbitrary, so this is noise. Use a median imputer.
- The comment says `normalize` makes the data "approximately Gaussian". It does not: it scales each row to length 1 (lesson 04).
- The colour map is a fixed dict for labels 0, 1, 2 and −1. A fourth cluster raises a `KeyError`.
- `silhouette_score(X, labels)` treats the noise label −1 as one more cluster. Score only the clustered points: `mask = labels != -1`, then `silhouette_score(X[mask], labels[mask])`. Report the noise share next to it.
