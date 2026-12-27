---
id: w26-01-pca-on-iris-scaling-decides
title: "PCA on Iris: scaling decides the answer"
week: 26
order: 1
minutes: 50
objectives:
  - explain why unscaled PCA on Iris gives one dominant component, and when scaling is the right choice
  - draw a scree plot from all components, not only the ones you keep
  - run a notebook from a clean kernel to catch names that only exist in your session
  - attach labels to files by a normalised key and count the files that got no label
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/Using_Principal_Component_Analysis_on_the_Iris_Dataset.ipynb (Steps 1 to 6: load Iris, PCA to 2 components, explained variance bar chart, loadings, k-means with 3 clusters)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/Midterm.ipynb (extra first cells: TSV to CSV conversion with the csv module, drop_duplicates on parentTconst)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/rgbw_with_label.ipynb (RGBW means per image, labels from train.csv mapped by file name, StandardScaler, PCA to 2 components)"}
verified: false
---
# PCA on Iris: scaling decides the answer

The COM221 exercise folder adds three small notebooks to what you saw in weeks 24 and 25. The Iris notebook is a standard PCA tutorial. It is worth reading carefully, because it skips the one decision that changes its result: whether to standardise the features first.

## Unscaled PCA follows the largest variance

PCA finds the directions of largest variance. If one feature has a much larger variance than the others, the first direction points almost along that feature. That is a property of the units, not of the data's structure.

The four Iris features are in centimetres. Their sample variances are about 0.69 (sepal length), 0.19 (sepal width), 3.12 (petal length) and 0.58 (petal width). Petal length dominates:

| PCA input | PC1 share | PC2 share | PC1 + PC2 |
|---|---|---|---|
| raw centimetres (the notebook) | 92.5% | 5.3% | 97.8% |
| standardised features | 73.0% | 22.9% | 95.8% |

On raw data, the PC1 weights are about 0.36, −0.08, 0.86 and 0.36. PC1 is mostly petal length.

Which version is right? Both are defensible here:

- **Do not scale** when all features share one unit and their spread is meaningful. A 1 cm difference in petal length really is larger than a 0.2 cm difference in sepal width.
- **Scale** when the features have different units (cm, kg, years) or very different ranges for reasons that do not matter. Otherwise the feature with the largest numbers wins by default.

The mistake is not the choice. The mistake is not making it on purpose and not saying which one you made.

## A scree plot needs all the components

The notebook fits `PCA(n_components=2)` and then draws a bar chart of the two explained variance ratios. That chart cannot tell you whether 2 was a good choice, because it never shows what the other components hold. Fit PCA with all components first, plot every ratio (and the cumulative sum), and only then decide how many to keep:

```python
from sklearn.decomposition import PCA

pca_all = PCA().fit(X)              # all 4 components
ratios = pca_all.explained_variance_ratio_
print(ratios.round(3), ratios.cumsum().round(3))
```

## A notebook that only runs in your session

Step 5 computes loadings with `index=iris.feature_names`, but the dataset was loaded as `sf`, not `iris`. In a fresh kernel this line raises `NameError`. If it ever ran for the author, `iris` must have existed in their session from earlier work that is no longer in the notebook.

The fix for this class of bug is a habit, not a code change: before you hand in or share a notebook, choose **Restart kernel and run all**. Every cell must run, top to bottom, in a new process.

## Does PCA help k-means here?

Step 6 clusters the two components with k-means (k = 3). Against the true species, the adjusted Rand index (week 25) is 0.716 on the two raw components and 0.730 on all four raw features. Dropping two components cost almost nothing, and it did not help either. On Iris, PCA is useful for drawing the data, not for improving the clusters.

## Two small bugs in the other notebooks

**The midterm's first cells.** The COM221 copy of the midterm starts with a conversion of `title.episode.tsv` to CSV, row by row with the `csv` module. Then it removes duplicates on `parentTconst` and keeps only a column called `seriesID`. That column does not exist in this file, so the cell fails with `KeyError` before it writes anything. Fix the name, and a second
problem appears: the cell writes its result back to `output_file.csv`, the file it just read. Run it twice and the second run works on
the already-reduced table. Two lessons:

1. `pd.read_csv("title.episode.tsv", sep="\t")` reads the file directly. The conversion step is not needed.
2. Write results to a new file name. Then a failed cell cannot damage your input.

**Labels by file name.** `rgbw_with_label.ipynb` looks up each image's label with the key `f"train_data/{name}"`. If `train.csv` stores names with another folder prefix, a different slash or different capital letters, every lookup returns NaN, and nothing warns you. After a join like this, always count the rows that got no label:

```python
unmatched = df["Label"].isna().sum()
assert unmatched == 0, f"{unmatched} images have no label"
```

A safer key is the bare file name in one normal form: `PureWindowsPath(key).name.casefold()`. `PureWindowsPath` (from `pathlib`) splits on both `/` and `\` on every operating system.
