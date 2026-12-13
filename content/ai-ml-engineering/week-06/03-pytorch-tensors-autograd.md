---
id: w06-03-pytorch-tensors-autograd
title: "PyTorch tensors and autograd"
week: 6
order: 3
minutes: 45
objectives:
  - create tensors, and know their dtype, shape and device
  - move between NumPy and PyTorch, and know when memory is shared
  - compute gradients automatically with requires_grad and backward()
  - "avoid the classic autograd traps: accumulating .grad, tracking what shouldn't be tracked, .item() and .detach()"
  - check that autograd reproduces the backprop you wrote by hand
sources:
  - {id: yt-loeber-pytorch-tutorials, scope: "Videos 2-4: tensor basics, autograd, backpropagation (online, or transcripts loeber-pytorch-02 to 04)"}
  - {id: mml-book, scope: "5.6 Backpropagation and Automatic Differentiation (automatic differentiation)", page: 165}
verified: true
---
# PyTorch tensors and autograd

**PyTorch** is the library behind most modern AI models, including Llama, and most research code.
It's installed in your `datasci` environment (the CPU build, version 2.14). Two ideas make it up: a
**tensor**, which is a NumPy array that can live on a GPU, and **autograd**, which does the backward pass
from lesson 2 for you.

## Tensors

```python
import torch

t = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
t.shape, t.dtype, t.device        # torch.Size([2, 2]), torch.float32, device(type='cpu')

torch.zeros(3, 4); torch.ones(2); torch.arange(5); torch.randn(2, 3)   # like NumPy
t @ t; t.T; t.sum(dim=0); t.mean(); t.reshape(4, 1)                   # dim= instead of axis=
t[t > 2]                                                              # boolean masks, broadcasting: as in NumPy
```

Almost everything from weeks 3-4 carries over, with small renames (`dim` for `axis`, and `.view()`
alongside `.reshape()`).

**dtypes matter more than in NumPy.** Models use **float32** by default (and 16-bit types such as
bfloat16 for large models; week 12). Watch out:

- `torch.tensor([1, 2])` is **int64**; `torch.tensor([1.0, 2.0])` is float32.
- A NumPy float array arrives as **float64**: `torch.from_numpy(np.array([1.0]))` has dtype float64. Multiplying it
  with float32 model weights (`@`, or any layer) raises an error, so convert with `.float()`. Element-wise maths such as `+` gives no
  error: it silently converts the result to float64.

**NumPy interop.** `torch.from_numpy(a)` and `t.numpy()` **share memory** with the original: changing one
changes the other. `torch.tensor(a)` makes a copy.

**Devices.** `t.to("cuda")` moves a tensor to an NVIDIA GPU, and every tensor in an operation must be on
the same device. Your laptop has a GTX 1650 Ti, but the installed build is CPU-only (smaller download, and
fast enough for this week). The idiomatic line works everywhere:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"     # "cpu" here
```

## Autograd

Mark the tensors you want gradients for with `requires_grad=True`. PyTorch then records every operation
on them in a **computation graph**; `backward()` walks that graph in reverse, applying the chain rule
(lesson 2), and stores each gradient in `.grad`.

Week 4's example: $f(x, y) = x^2y + 3y$ at $(1, 2)$, whose gradient you computed as $[4, 4]$:

```python
p = torch.tensor([1.0, 2.0], requires_grad=True)
f = p[0] ** 2 * p[1] + 3 * p[1]
f.backward()
p.grad                              # tensor([4., 4.])
```

`backward()` needs a scalar (a loss), which is always the case in training.

## The four classic traps

**1. Gradients accumulate.** `backward()` *adds* to `.grad`; it doesn't overwrite it:

```python
x = torch.tensor(3.0, requires_grad=True)
(x ** 2).backward(); x.grad        # tensor(6.)
(x ** 2).backward(); x.grad        # tensor(12.), not 6!
x.grad.zero_()                      # reset (the trailing _ means "in place")
```

That's why every training loop calls `optimizer.zero_grad()` each step (next lesson). The accumulation
is deliberate: it lets you add up gradients over several small batches when a big one won't fit in memory.

**2. Updating weights must not be recorded.** The update `w -= lr * w.grad` is not part of the model, so
wrap it in `torch.no_grad()`. Use the same for evaluation and inference, which saves memory and time:

```python
with torch.no_grad():
    w -= lr * w.grad
```

**3. `.item()` for numbers.** `loss.item()` gives a plain Python float for logging. Appending `loss` itself to a
list keeps its whole computation graph alive: a common memory leak.

**4. `.detach()` to cut the graph.** `t.detach()` returns the same values with no gradient history, e.g.
before `.numpy()`, which refuses tensors that require gradients.

## Autograd = the backprop you wrote

PyTorch's built-in `torch.nn.functional.cross_entropy` takes **logits** and integer labels and does the
softmax internally, stably (for logits $[2, 1, 0]$ and label 0 it gives 0.4076, as in lesson 2). Write
lesson 2's forward pass in PyTorch, call `backward()`, and the gradients match your NumPy ones to about
$10^{-6}$ (float32 precision). That's exercise 3. From here on you'll write only forward passes.

## Summary

- Tensors are NumPy-like arrays with a dtype (float32 by default for models) and a device (`"cpu"` or `"cuda"`).
- `torch.from_numpy` / `.numpy()` share memory; NumPy floats arrive as float64, so use `.float()`.
- `requires_grad=True` + `loss.backward()` fills `.grad` using the chain rule over the recorded graph.
- Zero gradients each step (they accumulate); update weights and evaluate inside `torch.no_grad()`; log with `.item()`; `.detach()` to cut the graph.
- `F.cross_entropy` takes logits and integer labels.

**Watch next:** Patrick Loeber's PyTorch tutorials 2-4 (online, or the transcripts offline): tensor basics, autograd, backpropagation.
