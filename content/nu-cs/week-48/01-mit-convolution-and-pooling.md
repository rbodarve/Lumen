---
id: w48-01-mit-convolution-and-pooling
title: "MIT lecture 3: convolution and pooling, checked"
week: 48
order: 1
minutes: 30
objectives:
  - compute the lecture's feature map and max-pooling examples by hand
  - explain why a matching 3×3 filter on a ±1 image scores 9
  - fix the lecture's convolution formula so it includes the stride
  - count the parameters of the lecture's Keras CNN and say where most of them sit
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L3.pdf (pp.1-19 images as numbers, classification, manual features and their problems, hierarchy of features; pp.20-26 fully connected layers lose spatial structure, 4×4 patches, filters, parameter sharing; pp.27-41 detecting an X with three 3×3 filters, the 5×5 image and 3×3 filter example, sharpen and edge kernels; pp.42-53 conv, ReLU, pool; the neuron formula, output volume h×w×d, max pooling, the Keras CNN code)"}
verified: false
---
# MIT lecture 3: convolution and pooling, checked

MIT 6.S191's third lecture (dated 9 January 2024) covers computer vision. Weeks 42 and 43 taught the same ideas from a different deck. This lesson recomputes the lecture's examples and fixes one formula and one code slide.

## Why not a dense layer?

The lecture starts with an image as a matrix of numbers in [0, 255]. An RGB image of 1080×1080 pixels holds 3,499,200 numbers. A dense layer would give each neuron 3.5 million weights. It would also throw away which pixels are neighbours. A convolutional layer fixes both problems: one small filter looks at one patch at a time, and the same filter slides over the whole image. This is **parameter sharing** (week 42, lesson 5).

## Detecting an X

The lecture draws X shapes on a 9×9 grid of +1 and −1 pixels. It uses three 3×3 filters: a diagonal, a small X (the centre and four corners) and an anti-diagonal. Each output value is the sum of the element-wise products of the filter and one patch.

- On a patch that matches the filter, every product is (+1)(+1) or (−1)(−1) = +1. Nine products give **9**, the largest possible score.
- The diagonal filter on an anti-diagonal patch scores only 1: four products are −1 and five are +1.

So a high score means "this patch looks like my filter".

## The worked feature map

The lecture's 5×5 image of 0s and 1s, filtered with [[1, 0, 1], [0, 1, 0], [1, 0, 1]] and stride 1, gives the 3×3 feature map

[[4, 3, 4], [2, 4, 3], [2, 3, 4]].

With stride 2 the filter visits only the four corners, giving [[4, 4], [2, 4]]. The output size per direction is (n − k + 2p)/s + 1 for input size n, filter size k, padding p and stride s (week 42, lesson 5).

The slides call the operation a convolution. Strictly, it is a cross-correlation: a true convolution flips the filter first. Deep-learning libraries skip the flip (week 42, lesson 5). This filter is symmetric, so here both give the same map.

The kernel slide shows three hand-made filters. The sharpen filter sums to 1, so it keeps a flat area unchanged. The edge (Laplacian) filter sums to 0, so a flat area gives 0. The Sobel filter responds to a horizontal edge: on a patch whose bottom row is 1 and the rest 0, it scores 1 + 2 + 1 = 4.

## A formula that forgets the stride

The lecture writes one output neuron as Σ_{i,j} w_ij x_{i+p, j+q} + b, summed over a 4×4 filter. This indexing is correct for stride 1 only. With stride s, output (p, q) starts at pixel (s·p, s·q), so the input index must be x_{i+sp, j+sq}. The next slide passes `strides=s` to Keras, which the formula does not reflect.

## Pooling and the output volume

A layer with d filters turns its input into a volume of size h × w × d: one feature map per filter. The receptive field of a neuron is the input patch it sees.

**Max pooling** with a 2×2 window and stride 2 keeps the largest value in each block. The lecture's example [[1, 1, 2, 4], [5, 6, 7, 8], [3, 2, 1, 0], [1, 2, 3, 4]] becomes [[6, 8], [3, 4]]. Pooling halves height and width and has no parameters.

## The Keras code slide

The code slide builds conv(32, 3×3) → pool → conv(64, 3×3) → pool → flatten → dense(1024) → dense(10, softmax). Two problems:

1. **The argument name.** The slide passes `filter_size=3`. Keras's `Conv2D` has no such argument; the name is `kernel_size`.
2. **No input shape.** The model never states its input. Assume 28×28×1 images with no padding. Then the parameter counts are:

| layer | output | parameters |
|---|---|---|
| conv 32, 3×3 | 26×26×32 | 3·3·1·32 + 32 = 320 |
| pool | 13×13×32 | 0 |
| conv 64, 3×3 | 11×11×64 | 3·3·32·64 + 64 = 18,496 |
| pool | 5×5×64 | 0 |
| dense 1024 | 1024 | 1,600·1024 + 1024 = 1,639,424 |
| dense 10 | 10 | 10,250 |

The total is 1,668,490. The two convolutions hold about 1% of it; the first dense layer holds 98% (week 43, lesson 2). The second pool floors 11/2 to 5, so it drops the last row and column.

## What to keep

- A filter's score is a dot product with one patch. A perfect match on ±1 pixels scores the number of pixels.
- Output size: (n − k + 2p)/s + 1. With a stride, the input index is s·p + i, not p + i.
- In a small CNN, most parameters sit in the dense layer after flattening, not in the convolutions.
