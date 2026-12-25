---
id: w48-02-mit-cnn-applications
title: "MIT lecture 3: detection, segmentation and steering"
week: 48
order: 2
minutes: 30
objectives:
  - explain why R-CNN is slow and what Faster R-CNN's region proposal network changes
  - compute the output size of a transposed convolution and trace one by hand
  - explain why the steering network predicts a mixture of Gaussians, not one angle
  - compute the negative log-likelihood of a steering angle under a mixture
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L3.pdf (pp.54-56 classification head, breast cancer screening; pp.57-61 object detection with class and box, region proposals, R-CNN with about 2,000 regions, Faster R-CNN with a region proposal network; pp.62-63 semantic segmentation with a fully convolutional network and Conv2DTranspose; pp.64-66 end-to-end driving from image and coarse map, P(θ|I, M) as a weighted sum of Gaussians; pp.67-70 summary)"}
verified: false
---
# MIT lecture 3: detection, segmentation and steering

The second half of lecture 3 keeps the convolutional feature extractor and changes only the head on top. This lesson goes through the four heads: class, box, per-pixel class and steering distribution.

```
image ─▶ conv + ReLU + pool, repeated ─▶ features ─┬─▶ softmax over classes      (classification)
                                                   ├─▶ class + box per region     (detection)
                                                   ├─▶ upsample to a class map    (segmentation)
                                                   └─▶ mixture of Gaussians       (steering)
```

## Classification

The classification head ends in a softmax: the lecture's portrait example outputs Lincoln 0.8, Washington 0.1, Jefferson 0.05 and Obama 0.05, which sum to 1 (week 38, lesson 6). The lecture's medical example, breast cancer screening from mammograms (McKinney et al., 2020), uses the same kind of head.

## Detection: where, not just what

A detector outputs, for each object, a class and a box (x, y, w, h) (week 42, lesson 6). The difficulty is that the number of objects is unknown.

- **The naive way** tries boxes at every position and size and classifies each. There are far too many.
- **R-CNN** first proposes about 2,000 candidate regions with a hand-made method. It then warps each region to a fixed size and runs the CNN on every region separately. That is 2,000 forward passes per image, so it is slow, and the proposal method does not learn.
- **Faster R-CNN** runs the CNN once on the whole image. A small learned **region proposal network** then proposes boxes from the shared feature map, and each box is classified from those features. Proposals and classification train together.

## Segmentation: a class for every pixel

Semantic segmentation outputs a class map of the same height and width as the image. The lecture's fully convolutional network first shrinks the image with convolutions, then grows it back with `Conv2DTranspose` layers.

A **transposed convolution** spreads each input value over a window: input value x_i adds x_i·k to the output, starting at position i·s. Overlapping windows add up. In 1-D, with input length n, filter size k, stride s and no padding, the output length is (n − 1)·s + k.

Example: x = (1, 2), k = (1, 1, 1), s = 2. The first value writes (1, 1, 1) at positions 0–2. The second writes (2, 2, 2) at positions 2–4. Position 2 gets both, so the output is (1, 1, 3, 2, 2), of length (2 − 1)·2 + 3 = 5. With k = 2 and s = 2, the windows do not overlap and each layer exactly doubles the size.

## Steering as a distribution

The lecture's driving example (Amini et al., ICRA 2019) maps a camera image I and a coarse route map M to a steering angle θ. At an intersection, both "turn left" and "turn right" can be correct. A network trained with mean squared error on such data learns the average, which is "straight ahead": into the kerb.

So the network outputs a **mixture of Gaussians** instead:

P(θ | I, M) = Σ_i φ_i · N(θ; μ_i, σ_i²).

Two output tricks keep the parameters valid:

- the weights φ come from a softmax, so they are positive and sum to 1;
- each σ = exp(a) for an unconstrained output a, so it is always positive.

The loss is the negative log-likelihood −log P(θ_true | I, M). Take two components with equal weights, μ = (−1, +1) and σ = 0.3 for both. For a driver who turned at θ = 1, the loss is 0.41. For θ = 0, between the two modes, it is 5.27. The mixture puts its probability on the two turns and almost none on the average.

## What to keep

- Classification, detection, segmentation and steering share the feature extractor; only the head changes.
- R-CNN runs the CNN once per proposal; Faster R-CNN runs it once per image and learns the proposals.
- A transposed convolution adds overlapping windows; its 1-D output length is (n − 1)·s + k without padding.
- When several answers are correct, predict a distribution (here a mixture) and train it with negative log-likelihood; MSE averages the answers.
