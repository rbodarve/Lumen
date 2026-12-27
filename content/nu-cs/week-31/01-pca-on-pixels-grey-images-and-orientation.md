---
id: w31-01-pca-on-pixels-grey-images-and-orientation
title: "PCA on pixels: grey images and object orientation"
week: 31
order: 1
minutes: 45
objectives:
  - turn a colour image into one grey channel with PCA and compare it with a fixed weighted sum
  - explain why PCA grey values are not comparable between two images
  - find an object's orientation from the principal axis of its pixel coordinates
  - say when the orientation is undefined and why the angle is only known up to 180 degrees
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/principalcomponentanalysisinimageprocessing.pdf (abstract, the PCA theory with equations 1 to 6, PCA use for image compression with Table 1 eigenvalues, PCA use for determination of object rotation, conclusion)"}
verified: false
---
# PCA on pixels: grey images and object orientation

The last reference in the paper's folder is a short conference paper on PCA in image processing. It shows two uses that differ from everything so far. In the first, the "features" are the three colour channels and the "samples" are pixels. In the second, the features are the x and y coordinates of an object's pixels. Both are useful for poster work, and both have a catch.

## The paper's PCA in one line

The paper writes PCA as y = A(x − m): subtract the mean vector, then multiply by a matrix A whose rows are the eigenvectors of the covariance matrix, sorted by eigenvalue. Because the rows are orthonormal, the inverse is x = Aᵀy + m. Keeping only the first l rows of A gives an approximate reconstruction. This is lesson 01 of week 29 in matrix form. Note that the paper's covariance divides by K, the number of samples, not K − 1; with millions of pixels the difference does not matter.

## Use 1: three colour channels to one grey channel

A colour image of M × N pixels has three planes, R, G and B. Flatten each plane into a vector of length M·N. Each pixel is now a sample with three features, and PCA on those 3 columns gives three components.

The usual grey conversion is a fixed weighted sum, I = w₁R + w₂G + w₃B, with weights chosen for human perception (a common choice is 0.299, 0.587 and 0.114). The paper's alternative is the first principal component: the weighting of R, G and B, with unit length, along which this image's pixels vary the most. That gives the grey image with the most contrast for this image.

For the paper's example image the eigenvalues are 0.6103, 0.3231 and 0.0418. They sum to 0.9752, not 1, so they are not shares. They are not variances of pixel values in the range 0 to 1 either: such a channel has a variance of at most 0.25, so three channels give at most 0.75. The paper does not state the scale. Only the ratios can be read. As shares, the first component holds about 63% of the colour variance and the first two about 96%.

Three properties matter in practice:

1. **The weights depend on the image.** Each image gets its own first component. A PCA grey value of 0.4 in one poster and 0.4 in another do not mean the same colour. For features that must be compared across posters, use a fixed formula, or fit one PCA on pixels pooled from all posters.
2. **The sign is arbitrary.** The first eigenvector can come out as (0.6, 0.6, 0.5) or (−0.6, −0.6, −0.5). The second gives a negative image. Fix the sign, for example so the grey image correlates positively with the mean of the three channels.
3. **The later components are not noise.** The second and third components of a colour image show colour contrasts (for example red against blue) with the brightness removed. The paper's figure shows them; they can be features in their own right.

## Use 2: the orientation of an object

Segment an object first, by thresholding or edge detection, to get a binary mask. Collect the column and row of every object pixel as an (x, y) pair. PCA on these pairs gives:

- the mean: the object's centre;
- the first eigenvector: the direction in which the object is longest;
- the eigenvalue ratio: how elongated the object is.

The angle of the first eigenvector gives the object's orientation. The paper tests this by rotating an image by a known angle and checking that the eigenvectors rotate with it. A synthetic check: a 120 × 30 pixel rectangle rotated by 30 degrees gives a first-axis angle of 29.99 degrees and an eigenvalue ratio of 16.

Two details bite in code:

- **Image rows grow downwards.** If you use the row index as y, angles come out mirrored. Use y = −row, or say explicitly that angles are measured clockwise.
- **The angle is known only up to 180 degrees.** v and −v describe the same axis, so report angles in the range 0 to 180.

And one limit: if the object is as wide as it is long, the two eigenvalues are equal and every direction is a principal axis. A square or a disc has equal eigenvalues (a synthetic 79 × 79 pixel square gives 520.08 twice), so the "orientation" PCA returns is arbitrary. Check the eigenvalue ratio before you trust an angle.

```python
import numpy as np

def pca_grey(img):
    """img: (H, W, 3) array. Returns an (H, W) array in [0, 1]."""
    x = np.asarray(img, float).reshape(-1, 3)              # one row per pixel
    xc = x - x.mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(xc, rowvar=False))
    e = vecs[:, -1]                                       # largest eigenvalue
    g = xc @ e
    if np.corrcoef(g, x.mean(axis=1))[0, 1] < 0:          # fix the arbitrary sign
        g = -g
    g = (g - g.min()) / (g.max() - g.min())
    return g.reshape(img.shape[:2])
```
