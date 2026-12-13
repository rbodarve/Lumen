---
id: w06-05-training-loops
title: "Training loops, data loaders and evaluation"
week: 6
order: 5
minutes: 50
objectives:
  - wrap data in a Dataset and iterate over mini-batches with a DataLoader
  - write a full training loop with epochs, a validation pass and logging
  - use model.train() / model.eval() and torch.no_grad() correctly
  - keep the best checkpoint with early stopping
  - make runs repeatable with seeds
sources:
  - {id: yt-loeber-pytorch-tutorials, scope: "Videos 9-11 and 13: Dataset and DataLoader, transforms, softmax and cross-entropy, a feed-forward network (online; transcripts pending)"}
  - {id: fsdl-l3-troubleshooting, scope: "2.3 Use memorization testing on training", page: 11}
verified: true
---
# Training loops, data loaders and evaluation

Lesson 4 trained on the whole dataset at every step and never checked unseen data. Real training feeds
**mini-batches** (week 4's SGD), loops over the data in **epochs**, and measures a **validation set** as it
goes (week 5's discipline). This lesson assembles the complete loop that you'll recognise inside every
training and fine-tuning script.

## Datasets and DataLoaders

A `Dataset` answers two questions: how many examples (`len`) and what example `i` is (`ds[i]`). For
tensors already in memory, `TensorDataset` does it. A `DataLoader` wraps a dataset and hands out
shuffled mini-batches:

```python
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset, random_split
from sklearn.datasets import load_digits

X, y = load_digits(return_X_y=True)                        # 1,797 images of 8x8 pixels (values 0-16)
X = torch.tensor(X / 16.0, dtype=torch.float32)            # scale to 0-1
y = torch.tensor(y)

ds = TensorDataset(X, y)
train_ds, val_ds = random_split(ds, [0.8, 0.2], generator=torch.Generator().manual_seed(0))  # 1,438 / 359

train_dl = DataLoader(train_ds, batch_size=64, shuffle=True)    # reshuffled every epoch
val_dl = DataLoader(val_ds, batch_size=256)                     # no shuffling needed

xb, yb = next(iter(train_dl))       # one batch: shapes (64, 64) and (64,)
```

For data too big for memory (images on disk, text files) you write your own `Dataset` class with
`__len__` and `__getitem__` that loads example `i` when asked; the DataLoader stays the same.

## train() and eval() modes

Some layers behave differently in training and in use: **dropout** (switched off at evaluation) and
**batch normalisation** (which uses stored statistics at evaluation). `model.train()` and `model.eval()`
switch the mode. They don't turn gradients on or off; that's `torch.no_grad()`'s job. Use both for evaluation:

```python
def evaluate(model, loader, loss_fn):
    model.eval()
    total_loss, correct, n = 0.0, 0, 0
    with torch.no_grad():
        for xb, yb in loader:
            logits = model(xb)
            total_loss += loss_fn(logits, yb).item() * len(yb)    # weight by batch size
            correct += (logits.argmax(dim=1) == yb).sum().item()
            n += len(yb)
    return total_loss / n, correct / n
```

Weighting each batch's mean loss by its size matters because the last batch is usually smaller.

## The full loop

```python
torch.manual_seed(0)
model = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(30):
    model.train()
    for xb, yb in train_dl:                  # one epoch = one pass over the training data
        opt.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        opt.step()
    val_loss, val_acc = evaluate(model, val_dl, loss_fn)
    print(f"epoch {epoch:2d}  val loss {val_loss:.3f}  val acc {val_acc:.3f}")
```

Before training, the validation loss is 2.32, close to $\log 10 = 2.30$: uniform guessing over 10 digits, as
lesson 2 predicted for a fresh network. After 30 epochs it reaches about 0.16, with about 94% validation
accuracy, in under two seconds on the CPU.

## Early stopping and checkpoints

Validation loss usually falls, flattens, then rises as the model starts to overfit (week 5). Keep a copy
of the best weights and stop once there's been no improvement for `patience` epochs:

```python
import copy
best_loss, best_state, bad_epochs = float("inf"), None, 0
for epoch in range(100):
    ...                                                  # train one epoch
    val_loss, _ = evaluate(model, val_dl, loss_fn)
    if val_loss < best_loss:
        best_loss, best_state, bad_epochs = val_loss, copy.deepcopy(model.state_dict()), 0
    else:
        bad_epochs += 1
        if bad_epochs >= patience:
            break
model.load_state_dict(best_state)                        # end with the best, not the last, weights
```

`copy.deepcopy` matters: `state_dict()` returns references to the live tensors, which keep changing as training continues.
In real projects you'd also `torch.save` the best state to disk, so a crash doesn't lose it.

## Repeatability

Randomness enters through weight initialisation, shuffling, dropout and data splits. `torch.manual_seed(0)`
(plus seeding NumPy and Python's `random` if you use them) makes a CPU run repeatable. When you compare two
ideas, use the same seed, and preferably a few seeds: differences smaller than the seed-to-seed spread aren't real.

A training loop can also fail quietly. The FSDL lecture's "memorisation test" is a quick check: a working
model and loop should be able to fit a tiny subset (one batch) almost perfectly. If not, there's a bug.
That's the first tool of the next lesson.

## Summary

- `TensorDataset` + `random_split` + `DataLoader(batch_size, shuffle=True)` give shuffled mini-batches; one epoch is one pass.
- `model.train()` / `model.eval()` switch layer behaviour; `torch.no_grad()` switches off gradient tracking. Evaluate with both.
- Weight batch losses by batch size when averaging.
- A fresh classifier's loss should be about $\log C$.
- Early stopping: keep a deep copy of the best `state_dict`, stop after `patience` epochs without improvement, and reload the best.
- Seed everything; compare ideas across seeds.

**Watch / read next:** Patrick Loeber's PyTorch tutorials 9-11 and 13 (online); FSDL lecture 3, section 2.3 (memorisation testing).
