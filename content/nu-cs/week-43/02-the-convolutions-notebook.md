---
id: w43-02-the-convolutions-notebook
title: The Convolutions notebook, checked
week: 43
order: 2
minutes: 30
objectives:
  - explain why the notebook reshapes the images to 60000×28×28×1 before the first Conv2D
  - apply the edge-detection kernel from the notebook and explain why flat regions give 0
  - compare the parameter counts of the dense and the convolutional Fashion-MNIST models
  - find five places where the notebook's text and code disagree
sources:
  - {id: nu-ccdeplrl, scope: "4 - What Computers See/python_implementation/Convolutions.ipynb (Fashion-MNIST DNN baseline, edge-detection kernel 8/−1, Conv2D(64,(3,3)) + MaxPooling2D(2,2) twice, reshape to 4-D, step-by-step build, visualising layer outputs for three test images, five exercises, MNIST cell)"}
verified: false
---
# The Convolutions notebook, checked

The notebook starts from a dense network on Fashion-MNIST: 28×28 grey images of clothes in 10 classes. It then puts two convolution and pooling blocks in front of the same dense layers. Its text reports about 87% test accuracy for the dense model and about 91% for the CNN; the saved runs give 0.8744 and 0.9089. The outputs come from TensorFlow 1.12, which logs accuracy as `acc`.

## A filter you can read

Before any learning, the notebook shows a classic hand-made filter for edge detection:

```text
-1 -1 -1
-1  8 -1
-1 -1 -1
```

The weights add up to 0. On a flat region, all nine pixels are equal, so the output is 8p − 8p = 0. Where brightness changes, the centre differs from its neighbours, and the output is large. A CNN learns its filters from data, but the first layer often ends up with edge detectors like this one.

## Why the reshape

`Conv2D` expects a 4-D tensor: (images, height, width, channels). Fashion-MNIST loads as (60000, 28, 28), with no channel axis because the images are grey. `reshape(60000, 28, 28, 1)` adds that axis. The dense model did not need it, because `Flatten` accepts any shape. `X[..., None]` or `np.expand_dims(X, -1)` does the same without typing the count.

## What the convolutions cost

| Model | Layers | Parameters |
|---|---|---|
| Dense | Flatten 784 → Dense(128) → Dense(10) | 100,480 + 1,290 = 101,770 |
| CNN | Conv(64) → pool → Conv(64) → pool → Flatten → Dense(128) → Dense(10) | 640 + 36,928 + 204,928 + 1,290 = 243,786 |

The shapes in the CNN go 28 → 26 → 13 → 11 → 5, so Flatten gives 5 × 5 × 64 = 1,600 values. The CNN has more than twice the parameters, and most of them sit in the first dense layer. The gain in accuracy does not come from fewer parameters. It comes from filters that look at local patches and are reused at every position.

## Where text and code disagree

1. **Which numbers to change.** Exercise 1 says "change the 32s to 16 or 64". The model that was run uses 64 filters in both layers. Only the step-by-step text uses 32 and then 64.
2. **What pooling removes.** The text says 2×2 pooling reduces the image "by 25%". It keeps one value out of four, so it reduces the image *to* 25%, which is by 75%.
3. **The shoe images.** The text says the test images at index 0, 23 and 28 are all shoes. The code plots images 0, 7 and 26. The notebook's own printout of the first 100 labels shows images 7 and 26 are class 6, shirts; only image 0 is a shoe (class 9). Set the indexes to 0, 23 and 28 to compare three shoes, as the text intends.
4. **The last code cell.** It loads `tf.keras.datasets.mnist`, the handwritten digits, not Fashion-MNIST. Its accuracy cannot be compared with the numbers above.
5. **"Remove the final convolution."** That last cell already has only one convolution. With one block, Flatten gives 13 × 13 × 32 = 5,408 values, and the model has 693,962 parameters, almost three times as many as the two-block CNN. Fewer convolutions can mean more parameters, because less pooling leaves a larger input for the dense layer.

The visualisation code also calls `activation_model.predict` twelve times inside its loop. One call per image, outside the loop, gives the same pictures.

## Summary

- An edge filter's weights add up to 0, so flat regions give 0.
- Conv2D needs a channel axis: (N, H, W, C).
- The CNN here has more parameters than the dense model; its advantage is local, shared filters.
- Pooling 2×2 keeps a quarter of the values.
- Removing pooling blocks can grow the dense layer and the parameter count.
