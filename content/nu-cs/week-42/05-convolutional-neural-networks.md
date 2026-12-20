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

**Example.** Use a diagonal filter with ones on its main diagonal and zeros elsewhere, and a bias of −2. A patch that contains a full diagonal line scores 3 − 2 = 1; anything less scores 0 or below. On an X, the feature map after ReLU has 1s along its main diagonal, where the X's down-sloping stroke matches the filter, and 0s elsewhere; the other stroke slopes the wrong way for this filter. On an O, only two corners of the map are 1, where short sloping parts of the ring match.

## Max pooling and flattening

Max pooling splits the feature map into non-overlapping 2×2 blocks and keeps the largest value of each. The 4×4 map becomes 2×2. With the diagonal filter above, the X pools to (1, 0, 0, 1) and the O to (0, 1, 1, 0). Flatten these four numbers into a column, and a small fully connected network can tell the letters apart easily.

## Two corrections and the key idea

- **"Apply another filter" for pooling.** Pooling has no weights; it only takes a maximum. Calling it a filter suggests it is learned. It is not.
- **The name.** The deck says the dot product "gives CNNs their name". The operation deep-learning libraries compute, sliding a filter without flipping it, is strictly a cross-correlation. Mathematical convolution flips the filter first. Because the filter is learned, the difference does not matter in practice, but the term is borrowed.

The deck never names the idea that makes CNNs scale: **weight sharing**. The same 9 weights and 1 bias are used at every position. A 3×3 filter has 10 parameters whether the image is 6×6 or 1,000×1,000. And because the same filter scans everywhere, a pattern is detected wherever it appears; pooling then makes the result tolerant to small shifts.

## Summary

- Fully connected layers need one weight per pixel per unit; that does not scale.
- Convolution: slide a small learned filter, take dot products, add a bias, then ReLU.
- Output size per direction: (input − filter)/stride + 1.
- Max pooling keeps each block's maximum and has no weights.
- Weight sharing: one filter's few parameters serve every position.
