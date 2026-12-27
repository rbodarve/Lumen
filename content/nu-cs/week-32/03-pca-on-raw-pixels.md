---
id: w32-03-pca-on-raw-pixels
title: "PCA on raw pixels: 12,288 features, few images, and what standardizing does"
week: 32
order: 3
minutes: 40
objectives:
  - explain why n images give at most n − 1 non-zero principal components, however many pixels each has
  - explain how standardizing every pixel changes which pixels drive the components
  - spot a label lookup that silently fills NaN when the file names do not match
  - say why a W channel defined as the mean of R, G and B adds nothing to PCA
sources:
  - {id: nu-ccadmacl, scope: "Scratch Code/ml-main: plot with pca table.ipynb (load_images, StandardScaler, PCA(2)), rgbw with label.ipynb and rgbw.ipynb (extract_rgbw_features, label mapping), Scratch Code/pcaAnalysis.py and imdbscrape.py (early sample sizes)"}
verified: false
---
# PCA on raw pixels: 12,288 features, few images, and what standardizing does

The `ml-main` folder holds the earliest experiments of the poster project. One notebook resizes every poster to 64 × 64, flattens it, standardizes it and runs PCA with two components. Two others compute the RGBW means that the project used later. These notebooks are short, and they raise questions that the later, longer code never answered.

## One row, 12,288 columns

A 64 × 64 colour image flattened is 64 × 64 × 3 = 12,288 numbers. The data matrix therefore has one row per poster and 12,288 columns, one per pixel and channel. Two facts follow.

- **The rank limit.** After centring, n rows span at most n − 1 directions. The notebook reads every .jpg in its folder and never prints how many. With 50 posters (the sample of the early `pcaAnalysis.py`, which used colour histograms instead of pixels), PCA could find at most 49 components with non-zero variance, whatever the number of pixels, and the other 12,239 would have zero variance. The explained-variance ratios of the first components are shares of those 49 directions, not of the "image space".
- **What a component is.** Each component is a 12,288-number vector, so it can be reshaped into a 64 × 64 × 3 image (an "eigenposter"). Showing the first two that way tells the reader what PC1 and PC2 respond to: overall brightness, a dark border, a bright centre. The notebook plots only the scores, so the axes have no meaning a reader can check.

## Standardizing every pixel

The notebook applies `StandardScaler` to the 12,288 columns before PCA. That gives each pixel position a variance of 1, however much it varies in reality. Pixels that barely change across posters (for example the corners, if many posters have a dark frame) get their small noise scaled up to the same weight as pixels in the centre, where the posters really differ.

A simulation shows the effect. 300 synthetic 32 × 32 grey images: every pixel is 0.5 plus noise (standard deviation 0.02), and each image adds a centred Gaussian bump (width 5 pixels, peak 0.2) times its own standard-normal brightness (`default_rng(0)`). The centre carries one real pattern; the border is nearly constant noise.

| Preprocessing | PC1's share of variance |
|---|---|
| centring only | 0.889 |
| standardizing each pixel | 0.358 |

The structure is the same in both cases; only the scaling differs. Standardizing gave the noisy border pixels as much weight as the informative ones, so the real pattern looks much weaker. For pixels, which already share one unit (0–255 intensity), the usual choice is to centre without standardizing. Week 24 and week 26 gave the opposite advice for tabular features in different units. The rule is the same in both cases: scale when the units differ, not by habit.

## The label lookup

The labelled notebook reads labels from a CSV whose `file_name` column, judging by the lookup, holds paths such as `train_data/poster.jpg`. It maps each image with `labels_dict.get(f"train_data/{x}", np.nan)`. If the CSV ever stores names without the folder, with a different folder or with a different case, every lookup returns NaN. Nothing fails; the label column is simply empty, and a later plot coloured by label shows one colour.

The safe pattern counts the misses and stops when there are any:

```python
labels = [labels_dict.get(f"train_data/{name}") for name in filenames]
missing = [n for n, lab in zip(filenames, labels) if lab is None]
if missing:
    raise ValueError(f"{len(missing)} images have no label, e.g. {missing[:3]}")
```

## The W channel

`extract_rgbw_features` defines W as the mean of R, G and B. Week 25 showed that adding the uint8 arrays wraps around; that bug is in these notebooks too. Even when computed correctly, W is an exact linear combination of the other three features. A covariance matrix with a redundant column has one zero eigenvalue, so PCA on R, G, B, W finds at most three non-zero components and spreads the W column's weight over them. The fourth feature adds a column to every table and nothing to the analysis.

## What to keep

The early notebooks were right to try PCA on raw pixels: it is the simplest unsupervised view of image data. A useful version would:

1. state the number of posters and the rank limit next to the explained-variance ratios;
2. centre the pixels without standardizing, or explain why standardizing helps;
3. show the first components as images;
4. check that every poster got a label before any plot that uses labels.
