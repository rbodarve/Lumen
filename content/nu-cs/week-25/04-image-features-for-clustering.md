---
id: w25-04-image-features-for-clustering
title: "Hand-made image features: colour, edges, texture and shape"
week: 25
order: 4
minutes: 45
objectives:
  - compute colour means, colour histograms, brightness, contrast and edge density from an image array
  - avoid uint8 overflow when combining image channels
  - explain local binary patterns and Hu moments, and transform features that span many orders of magnitude
  - spot features that add no information because they are exact combinations of others
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/finalAnalysis.ipynb (colour-based clustering of TV posters: extract_color_features with RGBW means, combined with IMDb rating, year and genres)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/imdbtempanalysis.ipynb (analyze_image: average colour, 8-bin histograms, Canny edge density, brightness, contrast, LBP histogram, Hu moments)"}
verified: false
---
# Hand-made image features: colour, edges, texture and shape

The final project clusters TV show posters. Before deep learning (the Deep Learning course comes later), you describe an image with a few dozen numbers that you design yourself. The two poster notebooks show the standard toolbox and three bugs worth knowing.

## An image is an array of small integers

`cv2.imread` returns an array of shape (height, width, 3) with dtype **uint8**: whole numbers from 0 to 255, in **BGR** order. Hence the notebooks' `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`. Both notebooks resize every poster to 224 × 336 pixels (`cv2.resize` takes width first). The 2 : 3 shape matches a typical poster, so little is distorted.

## The toolbox

| Feature | Computed as | Describes |
|---|---|---|
| colour means | mean of each channel | overall tint |
| colour histogram | counts of each channel in 8 bins | the spread of colours |
| brightness | mean of the grey image | light or dark |
| contrast | standard deviation of the grey image | flat or punchy |
| edge density | share of pixels marked by the Canny detector | busy or simple |
| LBP histogram | counts of local texture codes | texture: smooth, spotty, lined |
| Hu moments | seven numbers from image moments | shape, unchanged by shifts, scaling and rotation |

**Local binary patterns** compare each pixel with its P neighbours on a circle of radius R: brighter neighbours give 1, darker give 0, and the pattern of bits becomes a code. With `method="uniform"`, scikit-image keeps the patterns with at most two 0/1 changes around the circle and gives them P + 1 codes (0 to P). All the other patterns share one extra code (P + 1). So P = 8 gives **10 codes, 0 to 9**. The histogram of codes is the texture feature.

**Hu moments** are built from weighted sums of pixel intensities over the image. They are useful for shapes, but their values often span many orders of magnitude: the first is typically around 10⁻³, the last can be 10⁻²⁰ or smaller. Standardising such a column cannot help, because one value dominates. The usual fix is a signed log: $-\operatorname{sign}(h)\,\log_{10}\lvert h \rvert$.

## Bug 1: uint8 arithmetic wraps around

`finalAnalysis` computes a "white" channel as `w = (r + g + b) / 3`, where `r`, `g` and `b` are uint8 arrays. NumPy adds uint8 to uint8 **in uint8**, so every sum above 255 wraps around modulo 256 without a warning. A light grey pixel (200, 200, 200) has a true average of 200, but 600 wraps to 88, and the notebook gets **29.33**. Light posters become "dark" in the w feature.

Convert first: `w = (r.astype(np.float32) + g + b) / 3`, or simply `img.mean(axis=2)`.

## Bug 2: a feature that is an exact copy

Even when computed correctly, the mean of w is exactly the average of the three colour means:

$$\bar{w} = \tfrac{1}{3}(\bar{r} + \bar{g} + \bar{b}).$$

The fourth column adds no information. In PCA it produces a component with zero variance. In distance-based clustering it gives brightness extra weight. The same holds for brightness in `imdbtempanalysis`: OpenCV's grey value is a fixed weighted sum of R, G and B, so mean brightness is, up to rounding, a fixed weighted sum of the colour means. Before you add a feature, ask whether the others already determine it.

## Bug 3: an LBP histogram with too few bins

`imdbtempanalysis` counts the codes with `np.histogram(lbp, bins=np.arange(0, 10))`. Those are **10 edges**, which make **9 bins**. NumPy's last bin includes its right edge, so codes 8 and 9 land in the same bin: the last uniform pattern is merged with the "all other patterns" code. Use `bins=np.arange(0, P + 3)`, which gives 11 edges and 10 bins, one per code.

## What the clusters are about

`finalAnalysis` is titled "colour-based clustering", but its PCA input also holds the IMDb rating, the year and one 0/1 column per genre. After standardising, the many genre columns can easily outweigh four colour means, so the clusters may reflect genre more than colour. Decide what a cluster should mean, choose the features for that purpose, and keep outcome variables such as the rating *out* of the features if you want to ask later whether clusters differ in rating (lesson 05).

Finally, both notebooks choose posters with an unseeded random sample (lesson 03). Fix the sample before you compare any of these features across runs.
