---
id: w03-07-gradient-descent
title: "Gradients and gradient descent"
week: 3
order: 7
minutes: 55
objectives:
  - compute partial derivatives and collect them in a gradient
  - run gradient descent by hand on a function of one variable
  - choose a learning rate, and recognise one that is too small or too large
  - fit a straight line to data with gradient descent
sources:
  - {id: dlai-slides-math, scope: "C2_W2.pdf p. 2-60 (partial derivatives), p. 91-104 (gradient), p. 261-313 (gradient descent with one variable), p. 380-428 (linear regression)"}
  - {id: tb-linear-regression-straight-narrow, scope: "Whole post"}
verified: false
---
# Gradients and gradient descent

Lesson 6 found a minimum by solving an equation. For a model with millions of weights that is not possible. Gradient descent needs
only the slope at the place where you stand. Almost every neural network is trained with a version of it.

## Partial derivatives: move one input at a time

Take a function of two inputs, $f(x, y) = x^2 + 3xy$. The **partial derivative** with respect to $x$ treats $y$ as a fixed number,
and the other way round:

$$\frac{\partial f}{\partial x} = 2x + 3y \qquad \frac{\partial f}{\partial y} = 3x$$

At the point (1, 2) they are 8 and 3. A small step in $x$ changes $f$ by about 8 times the step. A small step in $y$ changes it by
about 3 times the step.

Put the partial derivatives into one vector, and you have the **gradient**:

$$\nabla f = \begin{bmatrix} 2x + 3y \\ 3x \end{bmatrix} \qquad \nabla f(1, 2) = \begin{bmatrix} 8 \\ 3 \end{bmatrix}$$

The gradient points in the direction in which $f$ **rises** fastest. So minus the gradient points downhill. A model with a million
weights has a gradient with a million numbers, one for each weight.

At the bottom of a valley, all partial derivatives are 0.

## Gradient descent: step downhill, repeat

$$x_{\text{new}} = x - \alpha \cdot f'(x)$$

The **learning rate** $\alpha$ (alpha) sets the size of the step. The minus sign gives the direction: if the slope is positive, the
function rises to the right, so $x$ must get smaller.

Example: $f(x) = (x - 3)^2$, with $f'(x) = 2(x - 3)$. Start at 0 with $\alpha = 0.1$:

1. $f'(0) = -6$, so $x = 0 + 0.6 = 0.6$.
2. $f'(0.6) = -4.8$, so $x = 0.6 + 0.48 = 1.08$.
3. $f'(1.08) = -3.84$, so $x = 1.08 + 0.384 = 1.464$.

It comes closer to 3 with every step. The steps get shorter by themselves, because the slope gets flatter. Note that **you compute
the slope again at each new point**.

## The learning rate decides

The same function and the same start, with other learning rates:

| α | First values of x | Result |
|---|---|---|
| 0.1 | 0.6, 1.08, 1.464, 1.771 | safe but slow |
| 0.5 | 3, 3, 3 | there in one step, by luck of this function |
| 0.9 | 5.4, 1.08, 4.536 | jumps over the minimum, but gets closer |
| 1.0 | 6, 0, 6, 0 | jumps forever |
| 1.1 | 6.6, −1.32, 8.184, −3.221 | moves away: it **diverges** |

You cannot know the best value before you start. Try values such as 0.1, 0.01 and 0.001, and plot the loss for each one:

- the loss falls very slowly: the rate is probably too small;
- the loss jumps up and down, or grows to `nan`: the rate is probably too large.

## Where you start can decide where you end

$f(x) = x^4 - 4x^2 + x$ has two valleys. With $\alpha = 0.02$:

- start at −2 → ends at −1.473, where $f = -5.444$, the global minimum;
- start at 2 → ends at 1.347, where $f = -2.619$, only a local minimum.

Gradient descent sees only the slope under its feet. It cannot know that a deeper valley exists. One remedy is to start from several
places and keep the best result.

Linear regression with the squared loss does not have this problem. Its loss has the shape of one bowl, so there is no second valley
to get stuck in.

## Fit a line

Three points: (1, 3), (2, 5), (3, 6). The model is $\hat{y} = mx + b$, and the weights are $m$ and $b$. The loss is half the mean of
the squared errors, with $n$ for the number of points:

$$L(m, b) = \frac{1}{2n} \sum_{i=1}^{n} (m x_i + b - y_i)^2$$

The chain rule gives the two partial derivatives. The 2 from the square cancels the 2 in the denominator. That is the only purpose
of the "half":

$$\frac{\partial L}{\partial m} = \frac{1}{n} \sum_{i=1}^{n} (m x_i + b - y_i)\, x_i \qquad
\frac{\partial L}{\partial b} = \frac{1}{n} \sum_{i=1}^{n} (m x_i + b - y_i)$$

In words: the slope for $b$ is the mean error, and the slope for $m$ is the mean of error times input.

Start at $m = 0$, $b = 0$. The errors are −3, −5 and −6, so the two partial derivatives are −31/3 = −10.33 and −14/3 = −4.67. With
$\alpha = 0.1$ the first step gives $m = 1.033$ and $b = 0.467$.

| Steps | m | b |
|---|---|---|
| 1 | 1.0333 | 0.4667 |
| 10 | 1.8282 | 0.9189 |
| 100 | 1.6107 | 1.4149 |
| 1000 | 1.5000 | 1.6667 |

```python
import numpy as np

x = np.array([1.0, 2.0, 3.0])
y = np.array([3.0, 5.0, 6.0])
m = b = 0.0
for step in range(1000):
    error = m * x + b - y          # both slopes use the same old m and b
    m, b = m - 0.1 * (error * x).mean(), b - 0.1 * error.mean()
print(round(m, 4), round(b, 4))    # 1.5 1.6667
```

**Change all weights at the same time.** If you update $m$ first and then use the new $m$ for the slope of $b$, you no longer follow
the gradient.

For a line you do not need gradient descent. An exact formula gives 3/2 and 5/3 at once. The method behind it, least squares, is
much older than computers: the post for this week tells how Legendre published it in 1805 and how Gauss then claimed to have used it
first. Gradient descent is for the cases without a formula, such as neural networks, or with too much data for it.

## Corrections for the slides

- **C2_W2.pdf p. 299**: the second step shows the derivative at the first point, 0.05. It must be the derivative at the new point,
  0.1447. The result on the slide, 0.1735, is right.
- **C2_W2.pdf p. 418**: the letter $m$ means two things in one formula, the slope of the line and the number of examples in
  $1/(2m)$. This lesson writes $n$ for the number of examples.

## Summary

- Gradient = all partial derivatives in one vector. It points uphill.
- Step: weights − learning rate · gradient. Compute the gradient again after every step.
- Too small a rate is slow, and too large a rate diverges. Look at the loss curve.
- It finds a valley, not always the deepest one.
