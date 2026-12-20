---
id: w41-06-mini-batch-training-in-practice
title: Mini-batch training in practice
week: 41
order: 6
minutes: 30
objectives:
  - compare batch, mini-batch and stochastic gradient descent on the same problem and budget
  - see why SGD with a fixed learning rate stays above the best loss
  - write a mini-batch loop in NumPy and with PyTorch's DataLoader
  - choose a batch size for a 4 GB GPU
sources:
  - {id: nu-ccdeplrl, scope: "3 - Neural Networks in Practice/Mini-Batches.pdf (comparison of gradient descent, stochastic gradient descent and mini-batch gradient descent)"}
verified: false
---
# Mini-batch training in practice

Lesson 05 compared the three variants in a table. This lesson runs them. The problem is deliberately simple, so that every difference comes from the batch size: linear regression with 1,000 examples, 3 features and a little noise. The best possible mean squared error (MSE) on this data, from least squares, is 0.0911.

## Same budget, different results

Each variant starts at zero weights and uses learning rate 0.05. The budget is counted in epochs, so each variant computes the same number of per-example gradients.

```text
                 updates     MSE after   updates     MSE after
                 per epoch   1 epoch     in 5 epochs 5 epochs
batch (B=1000)       1        4.25          5          1.89
mini-batch (32)     32        0.099       160          0.0913
SGD (B=1)        1,000        0.123     5,000          0.101
```

Three things stand out:

- **Batch GD** has barely started. Five careful steps are not enough at this learning rate.
- **Mini-batch** reaches the best possible loss (0.0911) within five epochs.
- **SGD** improves fast but stalls at 0.101. With one example per step, each gradient is noisy, and a fixed learning rate keeps the weights jittering around the minimum. Lowering the learning rate over the epochs fixes this; the exercise tries it.

Batch GD would catch up with a larger learning rate, because its gradient is exact. But in practice, mini-batch is the default: it makes many updates per epoch, its noise is moderate, and it uses vectorised hardware well.

## The loop in NumPy

```text
for each epoch:
    shuffle the example order
    for each batch of B indexes:
        gradient = mean of the per-example gradients in the batch
        weights -= learning_rate * gradient
```

Two details matter. Shuffle every epoch, so batches differ and no fixed order biases the updates. And use the batch **mean**, not the sum, so the learning rate does not have to change when B changes.

## The loop in PyTorch

```python
import torch
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(0)
X = torch.randn(1000, 3); y = X @ torch.tensor([2.0, -1.0, 0.5]) + 0.3 * torch.randn(1000)
loader = DataLoader(TensorDataset(X, y), batch_size=32, shuffle=True)
model = torch.nn.Linear(3, 1)
opt = torch.optim.SGD(model.parameters(), lr=0.05)
loss_fn = torch.nn.MSELoss()

for epoch in range(5):
    for xb, yb in loader:
        loss = loss_fn(model(xb).squeeze(1), yb)
        opt.zero_grad(); loss.backward(); opt.step()
print(len(loader), round(loss_fn(model(X).squeeze(1), y).item(), 3))   # 32 batches, MSE ≈ 0.09
```

`DataLoader` does the shuffling and batching. `len(loader)` is the number of iterations per epoch: 1,000/32 rounded up, so 32, with a last batch of 8. `drop_last=True` would drop that short batch.

## Choosing a batch size on a small GPU

On a 4 GB GPU, memory for activations usually sets the upper limit. A practical routine:

1. Start with 32 or 64.
2. Double the batch until memory runs out, then step back one size.
3. If you change B a lot, retune the learning rate; larger batches often allow a larger one.

Bigger is not automatically better: past a point, the extra examples barely reduce the noise (lesson 05), and very large batches can generalise worse.

## Summary

- At equal epochs, mini-batch reached the best loss; batch GD lagged; SGD stalled above it.
- SGD needs a decreasing learning rate to settle.
- Shuffle every epoch and average the gradient over the batch.
- `DataLoader(..., batch_size, shuffle=True)` gives n/B iterations per epoch, rounded up.
- On a small GPU, find the largest batch that fits, then tune the learning rate.
