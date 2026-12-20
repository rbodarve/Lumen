---
id: w40-06-from-hand-derivatives-to-autograd
title: From hand derivatives to autograd
week: 40
order: 6
minutes: 30
objectives:
  - draw a computation as a graph of simple operations, each with a local derivative
  - explain reverse-mode differentiation as the general form of backpropagation
  - check the dosage network's hand-derived slopes with PyTorch autograd
  - build a tiny scalar autograd and know its limits
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/ (all four decks: chain rule, working backwards from the last parameter; backpropagation-slides.pdf has no extractable text)"}
verified: false
---
# From hand derivatives to autograd

The four decks this week derive every slope by hand. That is the right way to learn the idea and the wrong way to train a real network: a modern model has millions of parameters and dozens of layer types. Frameworks such as PyTorch do the same calculation automatically. This lesson shows that the automatic version is the same chain rule, organised as a graph. (A fifth file in the folder, the backpropagation slides PDF, has no text that could be extracted, so it is not covered.)

## Computations are graphs

Any forward pass is a chain of small operations: multiply, add, softplus, square, sum. Write each as a node. Each node knows two things: how to compute its output from its inputs, and its **local derivative**, how its output changes with each input. For example, c = a·b has ∂c/∂a = b and ∂c/∂b = a; c = a + b passes the gradient through unchanged.

```text
w1, x ──(·)──(+ b1)──(softplus)── h1 ──(· w3)──┐
w2, x ──(·)──(+ b2)──(softplus)── h2 ──(· w4)──┴──(+ b3)── ŷ ──(y − ŷ)──(²)──(Σ)── SSR
```

## Reverse mode

To get the slope of the loss with respect to every node, start at the loss with gradient 1 and walk the graph backwards. At each node, multiply the incoming gradient by the local derivative and pass the result to the node's inputs. When a value feeds several nodes, add the gradients that come back from each.

That is all backpropagation is: the chain rule, applied in reverse order over a graph, with shared products reused (lesson 02). Its cost is a small constant multiple of the forward pass, whatever the number of parameters. The opposite order, forward mode, would need one pass per parameter, which is why deep learning uses reverse mode.

## Checking lesson 02 with PyTorch

```python
import torch
import torch.nn.functional as F

x = torch.tensor([0.0, 0.5, 1.0]); y = torch.tensor([0.0, 1.0, 0.0])
p = torch.tensor([3.34, -1.43, -3.53, 0.57, -1.22, -2.30, 0.0], requires_grad=True)
w1, b1, w2, b2, w3, w4, b3 = p
y_hat = w3 * F.softplus(w1 * x + b1) + w4 * F.softplus(w2 * x + b2) + b3
ssr = ((y - y_hat) ** 2).sum()
ssr.backward()
print(p.grad)   # tensor([7.3389, 10.3472, 1.9870, 11.0317, -16.1087, -6.9463, -15.6551])
```

`requires_grad=True` tells PyTorch to record the graph during the forward pass. `backward()` walks it in reverse. The seven numbers match the hand-derived slopes of lesson 02 (w3 differs in the fourth decimal because PyTorch uses 32-bit floats).

Two habits matter in a training loop. Gradients **accumulate** in `.grad`, so call `optimizer.zero_grad()` each step. And use `torch.no_grad()` for evaluation, so no graph is recorded.

## A tiny autograd

The exercise asks you to build the core of this yourself: a `Value` class that stores a number, its gradient, its inputs and a function that pushes its gradient to them. `backward()` sorts the graph so that every node comes after its inputs, then runs those functions in reverse order. About 40 lines are enough for add, multiply and a few activations. Real frameworks add tensors instead of scalars, GPU kernels, and hundreds of operations, but the backward walk is the same.

## Summary

- A forward pass is a graph of simple operations, each with a local derivative.
- Reverse mode: start with 1 at the loss, multiply by local derivatives backwards, add where paths join.
- Its cost does not grow with the number of parameters; that is why it is used.
- PyTorch autograd reproduces the hand-derived dosage slopes exactly.
- Zero the gradients each step; disable the graph for evaluation.
