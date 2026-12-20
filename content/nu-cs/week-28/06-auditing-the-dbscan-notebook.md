---
id: w28-06-auditing-the-dbscan-notebook
title: "Auditing a DBSCAN notebook: styles, labels, units and a fair comparison"
week: 28
order: 6
minutes: 40
objectives:
  - fix a notebook that fails on a renamed matplotlib style
  - check that plot labels match the columns plotted, and select columns by name
  - scan eps on scaled data and report clusters and noise share for each value
  - set up a fair comparison of DBSCAN and k-means on the same data
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/6 - DBSCAN Algorithm/implementation/DBSCAN.ipynb (Mall_Customers.csv, annual income and spending score, radius 3 and 4 points per core point, core mask, cluster and noise counts, silhouette, cluster plot, K-Means with 4 clusters)"}
verified: false
---
# Auditing a DBSCAN notebook: styles, labels, units and a fair comparison

The course's DBSCAN notebook clusters shopping-mall customers on two columns, annual income and spending score, first with DBSCAN and then with k-means. It is short, and that makes it a good audit exercise: in about twenty cells there are six things to fix. The data file, `Mall_Customers.csv`, is not part of the course folder, so this lesson works from the code.

## 1. The first cell fails on a current matplotlib

```python
plt.style.use('seaborn-whitegrid')
```

matplotlib 3.6 renamed the old seaborn styles to `seaborn-v0_8-...`, and later versions removed the old names. On matplotlib 3.10, `'seaborn-whitegrid'` is not in `plt.style.available`, and the cell raises an error before any analysis starts. Use `'seaborn-v0_8-whitegrid'`, or drop the line: a style only changes the look.

A notebook that depends on library versions should say which ones. A `requirements.txt` with pinned versions, or a cell that prints `matplotlib.__version__` and `sklearn.__version__`, saves the next reader this hunt.

## 2. Swapped axis labels

```python
plt.scatter(df.AnnualIncome, df.SpendingScore)
plt.xlabel("Spending Score")
plt.ylabel("Annual Income")
```

The x axis shows income but is labelled "Spending Score", and the y axis the other way round. A reader who trusts the labels will describe the clusters backwards. When you write a plot, take the labels from the same names you plot: `plt.xlabel("AnnualIncome")`, or better, let pandas do it with `df.plot.scatter(x="AnnualIncome", y="SpendingScore")`.

The model input is chosen with `df.iloc[:, [3, 4]]`, by position. If the CSV gains or loses a column, the model silently uses different features. Select by name: `X = df[["AnnualIncome", "SpendingScore"]].to_numpy()`.

## 3. A comment from another notebook

The cell that creates the DBSCAN model carries the comment `# Using the elbow method to find the optimal number of clusters`. DBSCAN has no number of clusters and no elbow method. Stale comments are worse than none: they tell the reader something false with the authority of the author. Delete or rewrite comments when you copy code.

## 4. A radius in two different units

The model uses `eps=3` and `min_samples=4` on the raw columns. In the common version of this data set, income is in thousands of dollars and the score runs from 1 to 100, so a radius of 3 means "3 thousand in income **or** 3 score points", and the two columns have different spreads. Lesson 05 explained why that makes one column dominate.

Also, `min_samples=4` counts the point itself, so it means "at least 3 others". The deck that goes with this notebook used "at least 4 others", which is `min_samples=5`.

The better practice is to standardise, then **scan** eps: for each of several values, record the number of clusters and the share of noise points. A table of eps, clusters and noise share, from a short loop (exercise 1), shows the range of eps where the result is stable. Pick a value in the middle of that range, and confirm it with a k-distance plot (week 24).

## 5. A silhouette that includes the noise

`metrics.silhouette_score(X, labels)` is computed on all labels, noise included, so the noise points are scored as one more cluster (week 26 lesson 05). Score the clustered points only and report the noise share next to it.

The core-point mask is also built twice under two names, `sample_cores` and `core_samples_mask`. One is enough.

## 6. A comparison that is not a comparison

The notebook ends with `KMeans(n_clusters=4)`: no seed, one start by default (lesson 04), and K = 4 with no reason given. Then it plots the result. Nothing compares the two methods.

A fair comparison uses the **same scaled data**, chooses each method's settings by a stated rule (silhouette or elbow for K; a stable eps range for DBSCAN), and puts the results side by side: number of clusters, noise share, silhouette on clustered points, and a short description of each cluster in the original units, for example "high income, low spending". That last part is what a marketing team would use, and it is where the two methods differ most visibly.
