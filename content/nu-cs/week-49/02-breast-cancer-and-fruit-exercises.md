---
id: w49-02-breast-cancer-and-fruit-exercises
title: "Exercises 3 and 4: a binary classifier and a fruit CNN"
week: 49
order: 2
minutes: 30
objectives:
  - choose an output layer and loss that fit a binary task, and explain why one-output categorical cross-entropy never learns
  - list the two preparation steps exercise 3 needs before training, scaling and a held-out test set
  - read exercise 4's notebook results and its parameter count
  - fix the class-name and output-size problems that appear when a fourth fruit is added
sources:
  - {id: nu-ccdeplrl, scope: "Exercises (CCDEPLRL_EXERCISES-main)/Exercise3.ipynb (breast cancer data set; seven steps: import, build, compile with SGD, categorical_crossentropy and accuracy, summary, fit, evaluate, save); exercise4.ipynb (instructions: 100-200 images of a new fruit, splits without duplicates, combine with apple, orange and banana, CNN, model.tflite, folder names; code: fruits.zip download, 32×32 images, batch 20, three Conv2D(32)/MaxPooling2D blocks, Dense(128), Dense(3), Adam, sparse categorical cross-entropy from logits, 10 epochs, saved outputs, TFLite conversion)"}
verified: false
---
# Exercises 3 and 4: a binary classifier and a fruit CNN

Exercise 3 is an empty notebook with seven headings. Exercise 4 is a worked CNN with instructions to extend it. Both run, but both hide a trap. This lesson finds them.

## Exercise 3: the breast cancer data set

The task: build, compile, train, evaluate and save a network on the breast cancer data set. scikit-learn ships the data with the library, so `sklearn.datasets.load_breast_cancer()` loads it with no download. It has 569 tumours with 30 features each. The label is 0 for malignant (212 cases) and 1 for benign (357). Note the direction: the "positive" class 1 is the harmless one.

### The loss the sheet asks for

The compile step asks for SGD, `categorical_crossentropy` and accuracy. The task has two classes, so there are two correct set-ups:

| output layer | labels | loss |
|---|---|---|
| Dense(1, sigmoid) | 0 or 1 | binary_crossentropy |
| Dense(2, softmax) | one-hot, from `to_categorical` | categorical_crossentropy |

The trap is mixing them: Dense(1, sigmoid) with categorical cross-entropy. Keras rescales each row of predictions to sum to 1 before taking the log. One column always rescales to exactly 1, and log 1 = 0. With Keras 3.13, predictions (0.9, 0.2, 0.4) against labels (1, 0, 1) give a loss of 8·10⁻⁸ with this mix and 0.415 with binary cross-entropy. The loss is zero whatever the weights, so nothing learns (week 47, lesson 4 shows the same trap in TensorFlow's low-level call).

With 16 hidden units, the sigmoid version has 30·16 + 16 + 16 + 1 = 513 parameters and the softmax version 530.

### Two steps the headings skip

- **Scaling.** The features range from 0 to 4,254 ("worst area"). Raw, these push sigmoid units to saturation and make SGD unstable. Standardize them, fitting the scaler on the training rows only (week 38, lesson 5).
- **A test set.** The headings go from "fit" straight to "evaluate". Evaluating on the training data measures memory, not generalization. Split off a test set first, stratified so both classes keep their proportions.

## Exercise 4: the fruit CNN

The worked notebook trains on 32×32 colour images of three fruits: 460 training, 66 validation and 130 test images. The model is the same three-block CNN as week 43's cat and dog notebook: three Conv2D(32, 3×3) + MaxPooling2D blocks, Dense(128) and Dense(3) logits, 36,291 parameters (week 43, lesson 1). With batch size 20, one epoch is 23 steps.

The saved outputs end with training accuracy 0.969 and validation accuracy 0.924 after 10 epochs, and test accuracy 0.946 (123 of 130). With 66 validation images, one image moves validation accuracy by 1.5 points, so differences of a few points between runs mean little.

### When you add the fourth fruit

The instructions ask you to collect 100–200 images of a new fruit and combine them with apple, orange and banana. Three lines then break:

1. **`Dense(3)`** must become Dense(4), or better Dense(len(class_names)).
2. **`class_names = ["apple", "banana", "orange"]`** is typed by hand. `image_dataset_from_directory` numbers classes by sorted folder name. Adding "mango" gives apple 0, banana 1, mango 2, orange 3. The hard-coded list then calls every mango "orange", and label 3 raises an IndexError. Use `train_ds.class_names` instead.
3. **The download.** The code fetches a different zip file from the one the instructions link to. Make sure all four classes come from the folders you built.

Two smaller slips: step 7 says to upload into the "exercise_3" folder, but step 6 creates "exercise_4". The deadline line is from the original course run.

### No duplicates across splits

The instructions rightly insist that no image appears in two splits. An image in both train and test inflates test accuracy, because the model has seen the answer. Exact copies are easy to find: hash each file's bytes and look for a hash that occurs in two splits. Resized or re-encoded copies have different bytes and need a perceptual hash or a visual check.

### Saving as TFLite

`TFLiteConverter` turns the Keras model into a compact file for phones. The Rescaling(1/255) layer is part of the model, so the app must feed raw 0–255 pixels at 32×32, exactly as in training.

## What to keep

- Binary task: Dense(1, sigmoid) + binary cross-entropy, or Dense(2, softmax) + categorical cross-entropy on one-hot labels. Never one output with categorical cross-entropy.
- Scale features on the training rows, and keep a test set the model never sees.
- Read class names from the data set, and size the output layer from them.
- Check for duplicate files across splits before you trust a test score.
