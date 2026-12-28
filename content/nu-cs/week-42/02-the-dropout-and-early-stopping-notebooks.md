---
id: w42-02-the-dropout-and-early-stopping-notebooks
title: The dropout and early-stopping notebooks
week: 42
order: 2
minutes: 25
objectives:
  - read the two MNIST notebooks and spot where their comments and code disagree
  - explain why the early-stopping callback never acts
  - design a comparison that could show what dropout does
  - write early stopping with a proper validation split in PyTorch
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/python_implementations/Dropout.ipynb and Early_Stoppingipynb.ipynb (MNIST, Flatten, Dense 128, Dropout 0.2, Dense 10, compile, fit for 5 epochs, EarlyStopping on val_loss with patience 3, save and reload)"}
verified: false
---
# The dropout and early-stopping notebooks

The two notebooks are the same MNIST program: Flatten, Dense(128, ReLU), Dropout(0.2), Dense(10, softmax), five epochs, evaluate, save, reload. The second adds an early-stopping callback. Both run without errors. Neither shows the technique it is named after.

## Comments that disagree with the code

- The markdown says "Use SGD as optimizer"; the code uses `'adam'`.
- The markdown says "Give validation data as testing features and labels"; the `fit` call passes no validation data at all.

Small things, but a reader who trusts the comments learns the wrong lesson. Keep notebook text and code in step, or delete the text.

## The early-stopping callback does nothing

The callback watches `val_loss`. Because `fit` has no validation data, Keras never computes `val_loss`. Keras then warns that early stopping is "conditioned on metric `val_loss` which is not available" and carries on. The notebook's own saved output shows that warning, then runs all five epochs to a test accuracy of 0.9768. Running the same pattern in Keras 3.13 confirms it: the logged metrics are only `accuracy` and `loss`, and the callback never stops training.

Even with validation data, the settings could hardly act: with patience 3 and only 5 epochs, training can stop at the earliest after epoch 4. Early stopping matters when you allow many epochs and let the callback choose.

The fix has two parts:

1. Give `fit` a validation set carved from the **training** data, for example `validation_split=0.1`. Do not pass the test set; lesson 01 explains why.
2. Allow enough epochs, say 50, and let patience decide.

## What would show dropout's effect?

The dropout notebook trains one model with dropout and reports its test accuracy. Without a model **without** dropout, there is nothing to compare. A minimal experiment:

- Train the same network twice, with and without the Dropout layer, same seed, same epochs.
- Plot training and validation loss for both.
- Expect the no-dropout model to reach lower training loss and a larger train–validation gap; the dropout model, a smaller gap.

On MNIST with 128 hidden units and five epochs, the difference may be small, because this network barely overfits in that time. Longer training or a bigger hidden layer makes it visible.

## Early stopping in PyTorch

PyTorch has no built-in callback; the loop is short enough to write:

```python
import copy

best, best_state, wait, patience = float("inf"), None, 0, 3
for epoch in range(50):
    train_one_epoch(model, train_loader)
    val = evaluate(model, val_loader)        # loss on the validation split
    if val < best:
        best, best_state, wait = val, copy.deepcopy(model.state_dict()), 0
    else:
        wait += 1
        if wait >= patience:
            break
model.load_state_dict(best_state)            # restore the best weights
```

`train_one_epoch` and `evaluate` stand for your own loops; `evaluate` should call `model.eval()` so dropout is off.

## Summary

- The notebooks' comments name SGD and validation data; the code uses Adam and none.
- Without validation data, `EarlyStopping(monitor='val_loss')` only warns and never acts.
- Use a validation split from the training data and enough epochs for patience to matter.
- To show dropout's effect, compare with and without it on the same setup.
