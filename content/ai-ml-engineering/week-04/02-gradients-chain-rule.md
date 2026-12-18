---
id: w04-02-gradients-chain-rule
title: "Gradients and the chain rule"
week: 4
order: 2
minutes: 45
objectives:
  - compute partial derivatives and assemble them into a gradient vector
  - read the gradient as the direction of steepest ascent
  - apply the multivariable chain rule on a computational graph
  - derive the gradient of the mean squared error for a linear model, and verify it numerically
sources:
  - {id: mml-book, scope: "5.2 Partial Differentiation and Gradients", page: 152}
  - {id: mml-book, scope: "5.3 Gradients of Vector-Valued Functions (Jacobian)", page: 155}
  - {id: mml-book, scope: "5.6 Backpropagation and Automatic Differentiation", page: 165}
verified: true
---
# Gradients and the chain rule

Models have many parameters (a small network has thousands, an LLM billions), so we need derivatives
of one number, the **loss**, with respect to many inputs at once. That collection is the **gradient**,
and computing it efficiently is what **backpropagation** does.

## Partial derivatives and the gradient

For $f(x, y)$, the partial derivative $\frac{\partial f}{\partial x}$ is the ordinary derivative in $x$
with $y$ held fixed. Stack all partials into a vector and you have the gradient:

$$f(x, y) = x^2 y + 3y \quad\Rightarrow\quad \nabla f = \begin{bmatrix} \partial f/\partial x \\ \partial f/\partial y \end{bmatrix} = \begin{bmatrix} 2xy \\ x^2 + 3 \end{bmatrix}$$

At the point $(1, 2)$: $\nabla f = [4, 4]$.

**What it means:** $\nabla f$ points in the direction of **steepest increase** of $f$, and its length
is how steep that is. So $-\nabla f$ is the direction of steepest decrease. Gradient descent (next
lesson) is simply "take a small step along $-\nabla f$, repeat".

The linear approximation generalises from lesson 1:
$f(\mathbf{x} + \mathbf{h}) \approx f(\mathbf{x}) + \nabla f(\mathbf{x}) \cdot \mathbf{h}$, where
the dot product (week 3) combines all directions at once.

A **numerical gradient** nudges one coordinate at a time:

```python
import numpy as np

def numerical_gradient(f, x, h=1e-5):
    grad = np.zeros_like(x, dtype=float)
    for i in range(x.size):
        step = np.zeros_like(x, dtype=float)
        step[i] = h
        grad[i] = (f(x + step) - f(x - step)) / (2 * h)
    return grad

def f(p):
    return p[0] ** 2 * p[1] + 3 * p[1]

numerical_gradient(f, np.array([1.0, 2.0]))    # ≈ [4. 4.]
```

This costs two function evaluations **per parameter**, which is hopeless for a billion parameters.
That's why backpropagation exists.

## The chain rule on a graph

When quantities feed into each other, the chain rule multiplies local derivatives along the path. If
$L$ depends on $z$ and $z$ depends on $w$:

$$\frac{\partial L}{\partial w} = \frac{\partial L}{\partial z}\,\frac{\partial z}{\partial w}$$

If $w$ affects $L$ through **several paths**, you add the contributions from each path.

Draw the computation as a graph. Take one prediction of a tiny model: $z = wx + b$, $\hat{y} = \sigma(z)$,
loss $L = (\hat{y} - y)^2$:

```text
w, x, b ──► z = w·x + b ──► ŷ = σ(z) ──► L = (ŷ − y)²
```

**Forward pass**: compute the values left to right and keep them. **Backward pass**: start from
$\frac{\partial L}{\partial L} = 1$ and multiply local derivatives right to left:

$$\frac{\partial L}{\partial \hat{y}} = 2(\hat{y} - y), \qquad
\frac{\partial L}{\partial z} = \frac{\partial L}{\partial \hat{y}}\,\sigma(z)(1 - \sigma(z)), \qquad
\frac{\partial L}{\partial w} = \frac{\partial L}{\partial z}\,x, \qquad
\frac{\partial L}{\partial b} = \frac{\partial L}{\partial z}$$

Each step reuses the one before, so **one backward pass gives the derivative with respect to every
parameter** at roughly twice the cost of a forward pass. That efficiency is backpropagation, the algorithm that
made deep learning practical. PyTorch automates it (week 6), and knowing what it computes makes its errors
understandable.

## Vector-valued functions: the Jacobian, briefly

If a function outputs a vector, its derivative is a **matrix**: the Jacobian, with one row per output
and one column per input. For a linear layer $\mathbf{z} = W\mathbf{x}$, the Jacobian with respect to
$\mathbf{x}$ is just $W$. The chain rule for vectors multiplies Jacobians, which is why deep learning is
so much matrix multiplication, forwards and backwards.

## Worked example: the gradient of mean squared error

For a linear model on data $X$ (shape $n \times d$), targets $\mathbf{y}$ and weights $\mathbf{w}$:

$$L(\mathbf{w}) = \frac{1}{n}\lVert X\mathbf{w} - \mathbf{y}\rVert^2 = \frac{1}{n}\sum_{i}(\mathbf{x}_i \cdot \mathbf{w} - y_i)^2
\quad\Rightarrow\quad \nabla_{\mathbf{w}} L = \frac{2}{n} X^\top (X\mathbf{w} - \mathbf{y})$$

The residual vector $X\mathbf{w} - \mathbf{y}$ holds each prediction's error; $X^\top$ distributes those
errors back onto the weights, feature by feature. In NumPy that's one line:

```python
def mse_grad(X, w, y):
    return 2 / len(y) * X.T @ (X @ w - y)
```

and you can verify it with `numerical_gradient`, which is exercise 2.

## Summary

- The gradient $\nabla f$ stacks the partial derivatives; it points uphill most steeply, so $-\nabla f$ is downhill.
- Numerical gradients cost two evaluations per parameter: fine for checking, far too slow for training.
- Chain rule on a graph: multiply local derivatives along a path, add over paths.
- Backprop = forward pass (store values) + backward pass (reuse partial results) = all gradients at once.
- MSE gradient for a linear model: $\frac{2}{n}X^\top(X\mathbf{w} - \mathbf{y})$.

**Read next:** Mathematics for Machine Learning sections 5.2, 5.3 and 5.6.
