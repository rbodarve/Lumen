---
id: w06-04-modules-losses-optimisers
title: "Modules, losses and optimisers"
week: 6
order: 4
minutes: 50
objectives:
  - build networks with nn.Linear, nn.Sequential and your own nn.Module subclass
  - inspect parameters, count them, and save and load a state_dict
  - pick the matching loss (CrossEntropyLoss, BCEWithLogitsLoss, MSELoss) for a task
  - use optimisers (SGD with momentum, AdamW) and write the standard five-line training step
  - avoid the plain-list trap when a module holds sub-layers
sources:
  - {id: yt-loeber-pytorch-tutorials, scope: "Videos 5-8: gradient descent with autograd, training pipeline, linear regression, logistic regression (online; transcripts pending)"}
  - {id: lilog-dl-overview, scope: "Toolkits and libraries", page: 11}
verified: true
---
# Modules, losses and optimisers

Lesson 3 gave you autograd. PyTorch's `torch.nn` and `torch.optim` packages add the rest: layers that
create and initialise their own parameters, ready-made loss functions, and optimisers that apply the
update rule. Every PyTorch training script, up to fine-tuning an LLM, uses these same pieces.

## Layers and nn.Sequential

```python
import torch
from torch import nn

layer = nn.Linear(4, 8)            # weight (8, 4), bias (8,): initialised for you (Kaiming-style uniform)
layer(torch.randn(5, 4)).shape      # torch.Size([5, 8]); computes x @ W.T + b

model = nn.Sequential(
    nn.Linear(2, 16),
    nn.ReLU(),
    nn.Linear(16, 2),               # 2 logits: one per class
)
sum(p.numel() for p in model.parameters())      # 82 = 2*16 + 16 + 16*2 + 2
```

Note that PyTorch stores the weight as `(out, in)` and computes `x @ W.T + b`; the maths is lesson 1's.
Calling `model(x)` runs `forward` (never call `model.forward(x)` directly; the call also runs PyTorch's hooks).

## Your own module

For anything beyond a straight chain, subclass `nn.Module`: create layers in `__init__`, and use them in `forward`.

```python
class MLP(nn.Module):
    def __init__(self, d_in, hidden, d_out):
        super().__init__()                      # required: sets up parameter registration
        self.fc1 = nn.Linear(d_in, hidden)
        self.fc2 = nn.Linear(hidden, d_out)

    def forward(self, x):
        return self.fc2(torch.relu(self.fc1(x)))
```

Assigning a layer to an attribute (`self.fc1 = ...`) **registers** it, so its parameters show up in
`model.parameters()`, move with `model.to(device)` and get saved. **The trap:** layers kept in a plain Python
list (`self.layers = [nn.Linear(...), ...]`) are *not* registered, so the optimiser never sees them and they
never train. Use `nn.ModuleList` (exercise 2).

**Saving and loading:** `torch.save(model.state_dict(), "model.pt")` saves a dict of parameter tensors.
Load them into a freshly built model of the same shape with `model.load_state_dict(torch.load("model.pt"))`.
(This is how open-weight LLMs ship: an architecture in code plus files of weights.)

## Losses

Match the loss to the output:

| Task | Model outputs | Loss | Targets |
|---|---|---|---|
| multi-class classification | $C$ logits | `nn.CrossEntropyLoss()` | integer class labels (int64) |
| binary / multi-label | 1 logit per label | `nn.BCEWithLogitsLoss()` | floats 0.0 / 1.0 |
| regression | numbers | `nn.MSELoss()` (or `nn.L1Loss()` for MAE) | floats |

Both classification losses take **logits** and apply softmax or sigmoid internally, in a numerically stable
way. The classic bug is adding your own softmax at the end of the model *and* using `CrossEntropyLoss`:
it still trains, but worse, because softmax gets applied twice.

## Optimisers and the training step

An optimiser holds references to the parameters and knows the update rule:

```python
opt = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)      # week 4's SGD + momentum
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
```

**AdamW** is the default choice today, and it's what LLMs are trained and fine-tuned with. Adam keeps two
running averages per parameter: of the gradient (momentum) and of its square, and it scales each
parameter's step by the latter, so every parameter gets a sensible step size without much tuning. The "W"
applies weight decay (week 5's L2 idea) correctly, decoupled from those averages. Typical learning rates are about
$10^{-3}$ for small models and $10^{-5}$ to $10^{-4}$ when fine-tuning large ones.

The **training step** is always the same five lines:

```python
from sklearn.datasets import make_moons
X, y = make_moons(n_samples=500, noise=0.2, random_state=0)     # two interleaved half-circles
X = torch.tensor(X, dtype=torch.float32)
y = torch.tensor(y)                                             # int64 labels

torch.manual_seed(0)
model = nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 2))
opt = torch.optim.AdamW(model.parameters(), lr=0.01)
loss_fn = nn.CrossEntropyLoss()

for step in range(500):
    opt.zero_grad()                 # 1. clear old gradients (they accumulate)
    logits = model(X)               # 2. forward
    loss = loss_fn(logits, y)       # 3. loss
    loss.backward()                 # 4. backward: fills p.grad for every parameter
    opt.step()                      # 5. update every parameter

with torch.no_grad():
    accuracy = (model(X).argmax(dim=1) == y).float().mean().item()     # ≈ 0.97
```

On this data logistic regression gets about 0.87 (it can only draw a straight line), and the small MLP
about 0.97 on the training set. (Those are training scores; next lesson adds proper validation.)
`torch.manual_seed` makes the random initialisation repeatable.

## Summary

- `nn.Linear(d_in, d_out)` creates and initialises its parameters; `nn.Sequential` chains layers.
- Subclass `nn.Module` for custom models: layers in `__init__`, computation in `forward`; call `model(x)`.
- Register sub-layers as attributes or with `nn.ModuleList`, never in a plain list.
- `state_dict()` / `load_state_dict()` save and load weights.
- CrossEntropyLoss (logits + int labels), BCEWithLogitsLoss (logits + 0/1 floats), MSELoss; don't add your own softmax.
- AdamW is the default optimiser. The step: `zero_grad`, forward, loss, `backward`, `step`.

**Watch next:** Patrick Loeber's PyTorch tutorials 5-8 (online).
