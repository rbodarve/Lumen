---
id: w42-05-convolutional-neural-networks
title: Convolutional neural networks, step by step
week: 42
order: 5
minutes: 30
objectives:
  - explain why a fully connected layer scales badly with image size
  - compute a feature map by sliding a filter, adding a bias and applying ReLU
  - apply 2×2 max pooling and flatten the result for a classifier
  - name weight sharing as the main reason convolutions scale, and correct two of the deck's terms
sources:
  - {id: nu-ccdeplrl, scope: "4 - What Computers See/Convolutional Neural Network.pdf (images as numbers, O and X on 6×6 pixels, 36 inputs, 100×100 images, filter or kernel, dot product, bias, feature map, stride, ReLU, max pooling, flatten, fully connected classifier)"}
verified: false
---
# Convolutional neural networks, step by step

The CNN deck classifies two letters, O and X, drawn on a 6×6 grid of black (1) and white (0) pixels. It first shows why an ordinary network struggles with images, then builds a convolutional network one operation at a time.

## Why not a plain network?

Flatten the 6×6 image into 36 inputs, and each hidden unit needs 36 weights. For a 100×100 image, it needs 10,000 weights per hidden unit, and a colour photo of 1,000×1,000 pixels would need 3 million. Worse, a plain network treats a pixel's position as fixed: an X shifted one pixel to the right looks like a completely different input.

## The convolution step

A **filter** (or **kernel**) is a small grid of weights, usually 3×3. It starts with random values and is learned by backpropagation like any other weight.

```text
6×6 image ──(3×3 filter, stride 1, + bias)──▶ 4×4 feature map ──ReLU──▶ 4×4 ──(2×2 max pool)──▶ 2×2 ──flatten──▶ 4 inputs ──▶ classifier
```

1. Place the filter on the top-left 3×3 patch of the image.
2. Multiply each overlapping pair of numbers and add the products: a dot product.
3. Add the bias and write the result into the **feature map**.
4. Slide the filter one pixel right (stride 1) and repeat; at the row's end, move down one pixel.

A 6×6 image and a 3×3 filter give (6 − 3)/1 + 1 = 4 positions per direction, so a 4×4 feature map. Then ReLU sets the negative values to 0.

**The deck's example.** The trained filter has ones on its anti-diagonal (top right to bottom left) and zeros elsewhere, and the bias is −2. A patch that contains a full up-sloping line scores 3 − 2 = 1; anything less scores 0 or below. The deck applies it to the **O**. Its top-left patch scores 3, so the first feature-map value is 1, and the full map is (1, −1, −2, −1 / −1, −2, −1, −2 / −2, −1, −2, −1 / −1, −2, −1, 1). After ReLU, only the top-left and bottom-right corners are 1: there, short up-sloping parts of the ring match the filter. On the X, the same filter gives 1s along the map's anti-diagonal, where the X's up-sloping stroke matches.

## Max pooling and flattening

Max pooling splits the feature map into non-overlapping 2×2 blocks and keeps the largest value of each. The 4×4 map becomes 2×2. With the deck's filter, the O pools to (1, 0, 0, 1) and the X to (0, 1, 1, 0). Flatten these four numbers into a column and feed them to the deck's small classifier: one ReLU unit with weights −0.8, −0.07, 0.2, 0.17 and bias 0.97, then two outputs. For the O the unit gives 0.34, and the outputs are 0.998 for O and 0.002 for X, the deck's rounded 1 and 0. For the X the unit gives 1.10, and the outputs flip to −0.01 for O and 1.01 for X.

The exercises use the mirror-image filter, with ones on the main diagonal. It swaps the two pooled patterns: the X gives (1, 0, 0, 1) and the O gives (0, 1, 1, 0). A classifier trained with one filter would have to be retrained for the other.

## Two corrections and the key idea

- **"Apply another filter" for pooling.** Pooling has no weights; it only takes a maximum. Calling it a filter suggests it is learned. It is not.
- **The name.** The deck says the dot product is "what gives Convolutional Neural Network their name". The operation deep-learning libraries compute, sliding a filter without flipping it, is strictly a cross-correlation. Mathematical convolution flips the filter first. Because the filter is learned, the difference does not matter in practice, but the term is borrowed.

The deck never names the idea that makes CNNs scale: **weight sharing**. The same 9 weights and 1 bias are used at every position. A 3×3 filter has 10 parameters whether the image is 6×6 or 1,000×1,000. And because the same filter scans everywhere, a pattern is detected wherever it appears; pooling then makes the result tolerant to small shifts.

## Summary

- Fully connected layers need one weight per pixel per unit; that does not scale.
- Convolution: slide a small learned filter, take dot products, add a bias, then ReLU.
- Output size per direction: (input − filter)/stride + 1.
- Max pooling keeps each block's maximum and has no weights.
- Weight sharing: one filter's few parameters serve every position.
