---
id: w42-06-from-classification-to-object-detection
title: From classification to object detection
week: 42
order: 6
minutes: 30
objectives:
  - describe a bounding box by its corners and convert between pixel and normalised coordinates
  - add a box-regression head to a classifier and combine the two losses
  - measure box quality with intersection over union, which the deck omits
  - separate single-object localisation from true multi-object detection
sources:
  - {id: nu-ccdeplrl, scope: "4 - What Computers See/Object Detection.pdf (CNN recap, bounding box corners, annotation, YOLO pre-annotation, normalised coordinates, extra output layer with sigmoid units, L2 loss, bounding box regression)"}
verified: false
---
# From classification to object detection

The object detection deck extends the CNN of lesson 05. A classifier answers "what is in the image?". Object detection also answers "where?", by drawing a box around each object.

## Bounding boxes

The deck describes a box by two corners: (x_min, y_min) at the top left and (x_max, y_max) at the bottom right. In images, y grows downwards. Other formats exist, such as centre plus width and height (used by YOLO), so always check which one a dataset uses.

Boxes are usually drawn by hand; this is **annotation**. The deck notes that a pretrained detector such as YOLO can draw boxes automatically, with varying precision. Treat those as **pre-annotations**: a person must check them, or the model learns the old detector's mistakes.

## Normalised coordinates

For training, coordinates are divided by the image size: x by the width and y by the height, so every value lies in [0, 1]:

```text
x_norm = x / width        y_norm = y / height
```

This makes targets independent of image size and keeps them on the same scale as other outputs. To draw a predicted box, multiply back by the width and height of the image you are drawing on.

The deck's example mixes two formats. Its dog box has corners (121, 86) and (477, 421) on a 620 × 620 image. Divided by 620, those corners are (0.195, 0.139, 0.769, 0.679). The deck instead shows (0.48, 0.40, 0.57, 0.54), still labelled as the corners. Those numbers are the YOLO format: centre x (121 + 477)/2/620 = 0.482, centre y 0.409, width 356/620 = 0.574 and height 335/620 = 0.540. Read them as centre and size, and they draw the right box; read them as corners, as the labels say, and they draw a different one. The deck's annotation tool, cvat.ai, can export either format, so check which one you have.

The deck's L2 losses over three epochs (0.1003, 0.0096, 0.0000157) come from unrounded targets. From the two-decimal values it displays, the sums of squared differences are 0.1009, 0.0102 and 0.000108.

## Two heads, two losses

The network keeps its convolutional layers and adds a second output layer:

```text
image ──▶ conv + pool layers ──▶ dense layers ─┬─▶ softmax head: class probabilities ──▶ cross entropy
                                               └─▶ 4 sigmoid units: box corners in [0,1] ──▶ L2 loss
```

The sigmoid keeps each predicted coordinate in [0, 1], matching the normalised targets. Learning the box with an L2 loss is **bounding box regression**. Training minimises one total loss, for example cross entropy + λ·L2, where λ balances the two tasks. The deck shows only the L2 part.

## Measuring a box: IoU

The deck gives no way to judge a predicted box. The standard measure is **intersection over union**:

```text
IoU = area of overlap / area of union
```

IoU is 1 for a perfect box and 0 for no overlap. A prediction usually counts as correct when IoU ≥ 0.5. L2 loss and IoU disagree in useful ways: a box shifted 10 pixels hurts a small object's IoU far more than a large one's, while the pixel L2 error is the same. That is one reason modern detectors train with IoU-based losses.

## One box is not detection

The deck defines detection as finding **all** objects in an image, but its network has one class head and one box. That is **single-object localisation**: it works when each image holds exactly one object. Real detectors predict many candidate boxes, each with a class and a confidence, then remove duplicates with **non-maximum suppression**: keep the most confident box and drop others that overlap it by more than an IoU threshold. YOLO and its successors work this way.

## Summary

- A box is two corners (or centre and size); y grows downwards.
- Normalise by image width and height for training; multiply back to draw.
- Add a 4-unit sigmoid head; train with cross entropy + λ·L2.
- IoU = overlap / union; IoU ≥ 0.5 is a common threshold.
- One head and one box is localisation; detection needs many boxes plus non-maximum suppression.
