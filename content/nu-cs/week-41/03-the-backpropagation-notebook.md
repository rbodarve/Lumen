---
id: w41-03-the-backpropagation-notebook
title: Auditing the backpropagation notebook
week: 41
order: 3
minutes: 30
objectives:
  - read the notebook's 1-2-2-1 ReLU network and its two-epoch training loop
  - find the deprecated PyTorch calls and the loss setting that silently does not apply
  - explain why, with the notebook's own seed, the first two layers get no gradient at all
  - rewrite the notebook in current PyTorch
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/python_implementation/Backpropagation.ipynb (seeds, Variable, nn.Sequential 1-2-2-1 with ReLU, SGD lr 1e-2, MSELoss arguments, two epochs printing weights, outputs, losses and gradients)"}
verified: false
---
# Auditing the backpropagation notebook

The course's backpropagation notebook builds a tiny network, runs two epochs, and prints the weights, the output, the loss and the gradients at each step. The idea is good: compare PyTorch's gradients with a hand calculation. Running it carefully shows three problems: old APIs, a loss setting that is ignored, and a network whose first two layers cannot learn.

## What it does

- Seeds NumPy with 68 and PyTorch with 0.
- One training example: input 1.0, target 1.0.
- A network of `Linear(1,2) → ReLU → Linear(2,2) → ReLU → Linear(2,1)`.
- Plain SGD with learning rate 0.01, for 2 epochs.
- Each epoch: print the weights, run forward, print output and loss, zero the gradients, run `backward`, print the gradients, step.

The derivative formulas are shown as images from an external article, and the "manual calculation" is a link to an online spreadsheet. Neither is visible offline.

## Old APIs

Three calls date from early PyTorch:

- `torch.autograd.Variable` has been unnecessary since PyTorch 0.4 (2018): tensors track gradients themselves with `requires_grad=True`.
- `torch.set_default_tensor_type` is deprecated; `torch.set_default_dtype` replaces it, and float32 is the default anyway.
- `torch.tensor(t1_u, ...)` copies an existing tensor and triggers a warning; `.clone().detach()` or using the tensor directly is the intended form.

`backward(retain_graph=True)` is also unneeded, because each epoch builds a new graph.

## The loss setting that does not apply

The notebook writes `MSELoss(size_average=False, reduce=False, reduction='sum')`. When the old `size_average` or `reduce` arguments are given, PyTorch derives the reduction from them and ignores `reduction`. `reduce=False` means no reduction, so the loss is actually `reduction='none'`: one squared error per element. With a single example this changes nothing, which is why nobody noticed. With two examples, the loss would be a vector, and `backward()` would fail because it needs a scalar. Pass only `reduction='sum'` (or the default `'mean'`).

## The first two layers never learn

Run the network with the notebook's seed (PyTorch 2.14, CPU). Both units of the first layer have negative weighted sums for input 1.0, so ReLU outputs 0 for both. Then:

- The second layer receives only zeros, so its weight gradients are zero.
- The first layer's units are in ReLU's flat part, so their gradients are zero too.
- Only the output layer's weights get a nonzero gradient.

Over the two epochs the loss drops from 2.90 to 2.77. All of that comes from the output layer and from the bias of the one live second-layer unit; no weight before the output layer changes. With only one input value, the first-layer units stay off for good. These are **dead ReLUs** (week 38, lesson 05), and here they occur at initialisation. The notebook's saved outputs show the same losses and the same zero gradients, so its own run had this problem. A careful reader would see the zeros in the printout; the notebook does not comment on them. Remedies include a different seed, more varied inputs, leaky ReLU, or nonzero bias initialisation.

## The notebook in current PyTorch

```python
import torch
from torch import nn

torch.manual_seed(0)
model = nn.Sequential(nn.Linear(1, 2), nn.ReLU(), nn.Linear(2, 2), nn.ReLU(), nn.Linear(2, 1))
x = torch.tensor([[1.0]]); y = torch.tensor([[1.0]])
loss_fn = nn.MSELoss(reduction="sum")
opt = torch.optim.SGD(model.parameters(), lr=1e-2)

for epoch in range(2):
    loss = loss_fn(model(x), y)
    opt.zero_grad()
    loss.backward()
    print(epoch, round(loss.item(), 4), model[0].weight.grad.flatten().tolist())
    opt.step()
```

It prints a loss of 2.8952 and then 2.7745, and the first-layer gradients are [0.0, 0.0] both times.

## Summary

- Drop `Variable`, `set_default_tensor_type` and the tensor copy; tensors track gradients directly.
- Old `size_average`/`reduce` arguments override `reduction`; here the loss is unreduced.
- With seed 0 and input 1.0, both first-layer ReLUs are dead, so no weight before the output layer learns.
- Read the gradients you print: a row of zeros is a finding.
