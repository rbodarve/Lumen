---
id: w42-03-the-gradient-descent-and-iris-notebooks
title: The gradient descent and Iris notebooks
week: 42
order: 3
minutes: 30
objectives:
  - find why the gradient descent notebook's stop callback can never fire
  - show that squared error on integer class labels gives the network nothing to learn
  - correct the Iris notebook's layer comment and its rounding of predictions
  - choose loss, labels and output layer that fit together
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/python_implementations/Gradient Descent Implementation.ipynb (callback on 'acc', Fashion-MNIST, Dense 512, SGD momentum 0, MeanSquaredError, batch size 10)"}
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/python_implementations/Iris_Dataset_using_TensorFlow.ipynb (load_iris, 75/25 split, to_categorical, Dense 3 sigmoid, Dense 3 softmax, SGD, 100 epochs batch size 1, np.round of predictions)"}
verified: false
---
# The gradient descent and Iris notebooks

Two more notebooks from the same folder. The first is meant to show plain and mini-batch gradient descent on Fashion-MNIST. The second trains a tiny network on Iris. The first has two bugs that together make it learn nothing; the second works but teaches two habits worth correcting.

## Gradient descent notebook: a callback that cannot fire

A custom callback stops training once accuracy passes 60%. It reads `logs.get('acc')`. Old Keras logged accuracy under `acc`; Keras 2.3 and later use the name you compiled with, here `accuracy`. A run in Keras 3.13 shows the logged keys are only `accuracy` and `loss`. So `logs.get('acc')` is always `None`, and the callback never stops anything. With `epochs=1` it would not matter anyway.

## Gradient descent notebook: the wrong loss

The model ends in Dense(10, softmax), so it outputs ten probabilities. The labels are integers 0–9. The loss is `MeanSquaredError`. Keras broadcasts the single label against the ten outputs, so for label y the loss is:

```text
L = (1/10) Σₖ (y − pₖ)²  =  y² − 2y·(1/10)·Σₖ pₖ + (1/10)·Σₖ pₖ²
```

Softmax makes Σₖ pₖ = 1, so the first two terms do not depend on the network at all. The only term the network can change is Σₖ pₖ², and that is smallest when all ten probabilities are equal. **Whatever the label, the loss pushes toward the uniform prediction 0.1 everywhere.** The label carries no information about which class is right.

A run in Keras 3.13 on a synthetic 10-class task confirms it: with this loss, accuracy stays near 10% over 30 epochs and the largest predicted probability stays below 0.21. The same network with `sparse_categorical_crossentropy` reaches 95%.

The fix is one word: `loss='sparse_categorical_crossentropy'` for integer labels, or one-hot labels with `categorical_crossentropy`. Squared error with one-hot labels would at least carry information, but cross entropy learns faster (week 41, lesson 04).

The rest of the notebook is fine. `momentum=0.0` gives plain SGD, and `batch_size=10` makes it mini-batch with 6,000 updates per epoch.

## Iris notebook

The notebook splits 150 flowers 75/25, one-hot encodes the labels, and trains a 4 → 3 → 3 network for 100 epochs with batch size 1. Three points:

- **"Add an input layer"** labels `Dense(3, activation='sigmoid', input_shape=(4,))`. That line creates the **hidden** layer of 3 units; `input_shape` only declares the size of the input. The input layer has no weights. The notebook's own `model.get_config()` output shows this: it lists an `InputLayer` with shape (None, 4) before the first `Dense`.
- **`np.round(model.predict(X_test))`** turns probabilities into 0/1 vectors. If no class has probability above 0.5, for example (0.45, 0.40, 0.15), the row becomes all zeros: no prediction at all. Use `argmax` along the class axis, which always picks exactly one class.
- **"Give validation data"** appears again in the markdown, but `fit` gets none. With 38 test flowers, every test flower moves the accuracy by 2.6 percentage points, so a single run's score is a rough estimate. The saved run reports test accuracy 1.0, all 38 right; another split or seed can easily lose one or two.

## Summary

- `logs.get('acc')` is always None in current Keras; the key is `accuracy`.
- Squared error between an integer label and softmax outputs is minimised by the uniform prediction, so nothing is learned.
- Integer labels + softmax → sparse categorical cross entropy.
- `Dense(..., input_shape=...)` is the first hidden layer, not an input layer.
- Turn probabilities into classes with argmax, not rounding.
