---
id: w26-04-clusters-versus-metadata-tests
title: "Clusters versus metadata: what ANOVA and chi-square can and cannot say"
week: 26
order: 4
minutes: 55
objectives:
  - read a one-way ANOVA across clusters and report an effect size (eta squared) next to the p-value
  - build a valid contingency table of clusters against a categorical label and summarise it with Cramér's V
  - handle cluster labels that start at 1 or include a noise label of minus one
  - remove three performance and safety faults from a feature pipeline (repeated file reads, eval, mixed-type arrays)
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/finalAnalysis.ipynb (get_imdb_data, create_dataset with sampleSize 10000, perform_pca_analysis with 2 components, analyze_clusters_with_metadata with one-way ANOVA, analyze_genre_distribution with a chi-square test, plot_clusters_with_genres)"}
verified: false
---
# Clusters versus metadata: what ANOVA and chi-square can and cannot say

`finalAnalysis.ipynb` is the cleanest version of the final project. It clusters about 10 000 posters on their colour, and then asks: do the clusters differ in IMDb rating, release year or genre? To answer, it runs a one-way ANOVA for the numbers and a chi-square test for the genres. Both tests are the right family. Both are used in a way that can mislead.

## 1. Significant is not the same as large

One-way ANOVA tests whether the mean rating is the same in every cluster. With thousands of posters, almost any difference becomes "significant".

A simulation makes this concrete. Take two groups of 25 000 ratings with standard deviation 1, whose means differ by 0.05 points. With `np.random.default_rng(1)`, ANOVA gives F = 34.0 and p ≈ 5 × 10⁻⁹. (Other seeds give F
between about 13 and 34, so p between about 3 × 10⁻⁴ and 5 × 10⁻⁹: always "significant".) The difference is real, and it is also tiny: nobody could see it on a poster.

So report an **effect size** next to the p-value. For ANOVA, the usual one is **eta squared**, the share of the total variance that the clusters explain:

$$\eta^2 = \frac{\sum_k n_k(\bar{y}_k - \bar{y})^2}{\sum_i (y_i - \bar{y})^2}.$$

In the simulation, η² = 0.0007: the clusters explain 0.07% of the rating variance. A common rough guide calls 0.01 small, 0.06 medium and 0.14 large. The notebook prints the mean, standard deviation and count per cluster, which is good. It should add η², because the p-value alone will always say "significant" at this sample size.

## 2. Labels that start at 1, and labels that mean "noise"

The analysis functions accept three clustering methods. Two of them break the code that follows:

- **Ward via SciPy.** `fcluster(Z, 3, criterion="maxclust")` returns labels **1, 2, 3**, not 0, 1, 2. `analyze_genre_distribution` loops `for cluster in range(n_clusters)`, that is 0, 1, 2. So it reports an empty "Cluster 0" full of NaN, and it never reports cluster 3.
- **DBSCAN.** Label −1 means noise, not a cluster. The ANOVA and the genre table treat the noise points as one more group, although they have nothing in common.

The general fix: never assume label values. Loop over `np.unique(labels)`, and drop −1 first when it means noise:

```python
keep = labels != -1
for c in np.unique(labels[keep]):
    ...
```

## 3. Build the contingency table you mean

For the chi-square test, the notebook needs one genre per show. It takes `genre_df[unique_genres].idxmax(axis=1)` over the one-hot genre columns. `idxmax` returns the **first** column that holds the maximum. Every genre a show has is a 1, so this picks the alphabetically first of its genres, not its main genre. A show with no genre at all has only zeros, and `idxmax` still returns the first column, `Action`.

So the table counts "Action" for every show that has Action, plus every show with no genre. The test result is about that artefact.

Two better options:

1. Use the genre order IMDb gives and take the first listed genre, with `"Unknown"` for an empty list. The notebook's plotting function already does this, so the plot and the test disagree.
2. Test each genre on its own: a 2 × k table of "has genre / does not" against the k clusters.

The chi-square test also needs enough expected counts (a common rule is at least 5 in most cells). Rare genres break that rule. Merge them into "Other" first.

As with ANOVA, the p-value will be tiny with 10 000 shows. Report **Cramér's V**, which scales chi-square to a value between 0 and 1:

$$V = \sqrt{\frac{\chi^2}{n \cdot (\min(r, c) - 1)}},$$

with r rows, c columns and n the total count. V near 0 means the clusters and genres are nearly independent.

## 4. Three pipeline faults

These do not change the result much, but each one costs time or safety.

**One file read per image.** `get_imdb_data` calls `pd.read_csv(csvPath)` inside the loop over images. With `sampleSize = 10000`, it reads the full metadata file (about 60 000 rows) 10 000 times. Read it once and index it:

```python
meta = pd.read_csv(csvPath).set_index("Slug")
row = meta.loc[imdb_id]
```

**eval on scraped text.** The genre list is stored as text such as `"['Drama', 'Crime']"`, and the notebook turns it back into a list with `eval`. `eval` runs any Python expression, so a crafted value in a scraped file could run code on your machine. `ast.literal_eval` accepts only literals (lists, strings, numbers), which is all you need.

**Numbers stored as text.** `np.append(features, imdb_id)` adds a string to a float array. NumPy then converts the whole array to strings: `12.5` becomes `'12.5'`. It only works later because scikit-learn converts numeric strings back to floats. Keep the id in its own column:

```python
row = {"imdb_id": imdb_id, **dict(zip(["r", "g", "b", "w"], features))}
```

Finally, `random.sample` runs without a seed, so every run analyses a different 10 000 posters (week 25, lesson 03). Call `random.seed(...)` once at the top and write the seed in your report.
