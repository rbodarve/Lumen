---
id: w29-02-choosing-components-and-filtering-noise
title: "Choosing the number of components and filtering noise on digits"
week: 29
order: 2
minutes: 45
objectives:
  - read a cumulative explained variance curve and find the smallest k for a target share
  - explain why a 2-D picture of the digits keeps less than a third of the variance
  - show with a simulation that reconstruction error against clean data is U-shaped in k
  - name what the eigenfaces example needs that an offline machine does not have
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/7 - Principal Component Analysis/implementation/Principal_Component_Analysis_In_Depth.ipynb (PCA for visualization: handwritten digits, what do the components mean, choosing the number of components, PCA as noise filtering, example: eigenfaces, summary)"}
verified: false
---
# Choosing the number of components and filtering noise on digits

The second half of the "PCA In Depth" notebook moves from 2 columns to 64. The digits dataset holds 1,797 images of 8 × 8 pixels, each pixel a grey level from 0 to 16. The notebook uses it for three jobs: a 2-D picture, choosing how many components to keep, and removing noise. Each job uses the same cumulative explained variance curve from lesson 01.

## A 2-D picture of 64 dimensions

`PCA(2).fit_transform(digits.data)` gives two numbers per image, and the notebook colours the scatter by the true digit. Some digits form clear groups; others overlap. Read the picture with its cost in mind: the first two components hold only about 28.5% of the variance. The overlaps may be real, or they may live in the 71.5% the picture leaves out. A 2-D PCA plot can show that classes separate; it cannot show that they do not.

## Components as a better basis

The notebook explains components with a basis argument. In the pixel basis, an image is the sum of 64 pixel values times 64 one-pixel images. Keeping the first 8 pixels rebuilds only the top row. In the PCA basis, an image is the mean image plus a weighted sum of component images, and the first 8 components already rebuild the digit's rough shape. The weights are the image's principal component scores. PCA picks the basis in which the first few terms carry the most variance.

## How many components?

The notebook plots `np.cumsum(pca.explained_variance_ratio_)` against the number of components. For digits:

| Target share of variance | Smallest k |
|---|---|
| about 74% | 10 |
| 90% | 21 |
| 99% | 41 |

The notebook's rough readings (75% at 10, about 20 for 90%, near 100% only at about 50) agree. To find k in code, take the first index where the cumulative sum reaches the target and add one, because index 0 is one component. scikit-learn does this for you when `n_components` is a float between 0 and 1: `PCA(0.90)` keeps the smallest k that reaches 90%.

A share target is a convention, not a law. The right k depends on the job: 2 or 3 for a picture, enough for a downstream model to keep its accuracy, or enough to keep the signal and drop the noise.

## Noise filtering

The notebook adds Gaussian noise with standard deviation 4 to every pixel, fits `PCA(0.50)` on the noisy images, and rebuilds them from the kept components. Half the variance of the noisy data needs 12 components. The rebuilt digits look cleaner.

The idea: the noise spreads its variance evenly over all 64 directions, while the digit signal is concentrated in the first few. Dropping the small components removes much more noise than signal.

A simulation can measure this, because here we still have the clean images. Mean squared error against the clean images:

| Images | MSE against clean |
|---|---|
| noisy | 16.1 |
| rebuilt from 5 components | 9.9 |
| rebuilt from 12 components | 7.3 |
| rebuilt from 20 components | 7.4 |
| rebuilt from 40 components | 11.2 |

The error is U-shaped. Too few components lose signal; too many bring the noise back. For this noise level the 50% rule happens to land near the bottom. With a different noise level it would not, and on real data you have no clean copy to check against. In practice, choose k by the downstream task, for example by cross-validating a model on the filtered features.

## Eigenfaces

The last example loads Labeled Faces in the Wild with `fetch_lfw_people`. That function downloads a large archive the first time it runs, so it fails on an offline machine; the exercises here stay with digits. The ideas carry over: each 62 × 47 image has 2,914 pixels, 150 components keep just over 90% of the variance, and each component reshaped to 62 × 47 is a face-like image. The notebook fits the same PCA twice in a row in this section; the second fit repeats the first.

## What the summary leaves for later

The notebook ends by warning that PCA is sensitive to outliers. One extreme row can pull the first axis towards itself, because variance squares distances. Robust variants exist; the practical habit is to look at the largest scores on each component before trusting it.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

X = load_digits().data
cum = np.cumsum(PCA().fit(X).explained_variance_ratio_)
k90 = int(np.argmax(cum >= 0.90)) + 1     # +1: index 0 is one component
print(k90, PCA(0.90).fit(X).n_components_)  # both 21
```
