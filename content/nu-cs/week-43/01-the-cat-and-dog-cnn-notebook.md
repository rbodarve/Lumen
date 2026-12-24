---
id: w43-01-the-cat-and-dog-cnn-notebook
title: The cat and dog CNN notebook
week: 43
order: 1
minutes: 30
objectives:
  - trace the image shape through the notebook's three convolution and pooling blocks
  - count the model's parameters by hand and see where most of them sit
  - explain how Keras assigns class numbers to folders, and why a hard-coded name list can swap them
  - name four smaller faults in the notebook and their fixes
sources:
  - {id: nu-ccdeplrl, scope: "4 - What Computers See/python_implementation/Cat_and_Dog_classification_using_CNN.ipynb (download, image_dataset_from_directory with train/validation/test folders, 32×32 images, batch 20, Rescaling, three Conv2D(32, 3) + MaxPooling2D blocks, Dense(128), Dense(3), Adam, SparseCategoricalCrossentropy(from_logits=True), 10 epochs, evaluate, prediction grid, model.save)"}
verified: false
---
# The cat and dog CNN notebook

The notebook trains a small CNN to tell cats from dogs. It reads the images from three folders: train, validation and test. The dataset is not on this machine, so this lesson checks the code and the arithmetic, not the accuracy.

## The pipeline

```text
folders ──image_dataset_from_directory──▶ batches of 20 × 32×32×3
   ──Rescaling(1/255)──▶ [Conv2D(32,3)+ReLU ─▶ MaxPool 2×2] × 3 ──▶ Flatten ──▶ Dense(128) ──▶ Dense(3) logits
```

`image_dataset_from_directory` resizes every image to 32×32 and makes one label per sub-folder. Putting `Rescaling(1./255)` inside the model is a good choice: the saved model expects raw pixels, so nobody can forget to scale them at prediction time.

## Shapes and parameters

Each 3×3 convolution without padding loses 2 pixels per direction. Each pooling halves the size and rounds down.

| Layer | Output | Parameters |
|---|---|---|
| Conv2D(32, 3) on 3 channels | 30×30×32 | 32 × (3·3·3 + 1) = 896 |
| MaxPooling2D | 15×15×32 | 0 |
| Conv2D(32, 3) | 13×13×32 | 32 × (3·3·32 + 1) = 9,248 |
| MaxPooling2D | 6×6×32 | 0 |
| Conv2D(32, 3) | 4×4×32 | 9,248 |
| MaxPooling2D | 2×2×32 | 0 |
| Flatten | 128 | 0 |
| Dense(128) | 128 | 128 × 128 + 128 = 16,512 |
| Dense(3) | 3 | 128 × 3 + 3 = 387 |

The total is 36,291. A filter's parameter count depends on the number of input channels, not on the image size. That is weight sharing again, from the CNN lesson. At 32×32 the image has only 2×2 positions left after three blocks. A cat's ears or a dog's snout cover just a few pixels at this size, so 32×32 limits what the model can learn.

## The class names can be swapped

`image_dataset_from_directory` sorts the sub-folder names alphabetically and numbers them from 0. With folders named `cats` and `dogs`, cats get label 0 and dogs get label 1. The notebook then writes `class_names = ["dog", "cat"]` by hand. With such folder names, every title in both image grids shows the wrong animal. The model itself is not affected: it learns the numbers, not the names.

The fix is to read the names from the dataset: `class_names = train_ds.class_names`. Never type a list that must match an order someone else chose.

## Four smaller faults

1. **`Dense(3)` for two classes.** The labels are only 0 and 1, so the third output is never the right answer. Training pushes it down, and it wastes parameters. Use `Dense(2)` with this loss, or `Dense(1)` with binary cross-entropy.
2. **The file name.** `model.save('fruitmodel.keras')` was copied from a fruit project. A wrong name causes confusion later.
3. **No guard against overfitting.** The notebook prints validation accuracy for 10 epochs, but it takes no action on it. Week 42's early stopping callback, with `restore_best_weights=True`, would keep the best epoch.
4. **The "Hyperparameters" heading.** Image size and batch size are hyperparameters, but the learning rate, the number of filters and the epochs are too. Only two of them are grouped under that heading.

## Summary

- 3×3 convolutions without padding take 2 pixels per direction; 2×2 pooling halves the size.
- A Conv2D layer has filters × (k·k·channels + 1) parameters, independent of image size.
- Keras numbers class folders alphabetically; take `class_names` from the dataset.
- The number of output units should equal the number of classes.
