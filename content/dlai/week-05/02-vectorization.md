---
id: w05-02-vectorization
title: "Vectorization: all examples at once"
week: 5
order: 2
minutes: 45
objectives:
  - replace a loop over examples with one matrix product
  - write the gradient of logistic regression without a loop
  - predict the result of broadcasting from the shapes
  - find the silent bug of a missing axis
sources:
  - {id: dlai-slides-dls, scope: "C1_W2.pdf p. 2-8 (notation, logistic regression), p. 22-38 (gradient for m examples, vectorization), p. 39-42 (broadcasting)"}
verified: false
---
# Vectorization: all examples at once

Training repeats one calculation for every example, in every step. A Python loop makes this slow. **Vectorization** means: give the whole
calculation to NumPy as one operation on arrays. The result is the same, and the code is shorter.

## How much faster?

Multiply two lists of one million numbers pairwise, and add the products:

```python
import time
import numpy as np

rng = np.random.default_rng(0)
a, b = rng.random(1_000_000), rng.random(1_000_000)

start = time.perf_counter()
total = 0.0
for i in range(len(a)):
    total += a[i] * b[i]
loop = time.perf_counter() - start

start = time.perf_counter()
total = a @ b
vector = time.perf_counter() - start
print(f"{loop * 1000:.0f} ms, {vector * 1000:.1f} ms")    # for example: 352 ms, 0.7 ms
```

In this run the loop took about 500 times as long. Your numbers will differ, but a factor of several hundred is typical here.

The processor does almost the same multiplications in both cases. The loop is slow because Python must check types and make new objects at
each step. NumPy does all of it in compiled code, which also handles several numbers with one instruction. A GPU goes further in the same
direction. So the rule is: **avoid a Python loop over examples or neurons.**

## The shape convention

The course puts each example in a **column**:

$$X = \begin{bmatrix} | & | & & | \\ x^{(1)} & x^{(2)} & \cdots & x^{(m)} \\ | & | & & | \end{bmatrix} \qquad \text{shape } (n_x, m)$$

Week 4 used the other way: one example per **row**, as in a table, in scikit-learn and in PyTorch. Both are correct. The formulas look
different, and this is a common source of confusion:

| | Examples in columns (this course) | Examples in rows (scikit-learn, PyTorch) |
|---|---|---|
| X | $(n_x, m)$ | $(m, n_x)$ |
| one neuron | $Z = \mathbf{w}^T X + b$ | $Z = X\mathbf{w} + b$ |
| a layer | $Z = WX + b$ | $Z = XW^T + b^T$ |

This week uses columns, so that the lessons match the slides. First ask in which direction the examples go. Then read the formula.

## Logistic regression without a loop

Three examples with two features. The weights are $w = (2, -1)$ and $b = 0.5$:

$$X = \begin{bmatrix} 1 & 1 & 2 \\ 3 & 1 & 0 \end{bmatrix} \qquad Y = \begin{bmatrix} 0 & 1 & 1 \end{bmatrix}$$

**Forward.** One product gives all scores:

$$Z = \mathbf{w}^T X + b = \begin{bmatrix} -0.5 & 1.5 & 4.5 \end{bmatrix} \qquad A = g(Z) = \begin{bmatrix} 0.378 & 0.818 & 0.989 \end{bmatrix}$$

**Gradient.** Week 4 gave the rule: the mean of error times input. In this course, `dZ` is short for "the derivative of the loss with
respect to Z". For logistic regression it is the error:

$$dZ = A - Y = \begin{bmatrix} 0.378 & -0.182 & -0.011 \end{bmatrix} \qquad dw = \tfrac{1}{m} X\, dZ^T \qquad db = \tfrac{1}{m} \sum_i dZ^{(i)}$$

Why is $X\, dZ^T$ correct? The shapes are $(2, 3) \cdot (3, 1) = (2, 1)$: one number per weight. The first is 1 · 0.378 + 1 · (−0.182) + 2 · (−0.011) =
0.173: feature 1 times error, added over the examples. The matrix product does the loop over the examples **and** the loop over the
features.

```python
import numpy as np

w, b = np.array([[2.0], [-1.0]]), 0.5
X = np.array([[1.0, 1, 2], [3, 1, 0]])
Y = np.array([[0, 1, 1]])
m = X.shape[1]

Z = w.T @ X + b
A = 1 / (1 + np.exp(-Z))
dZ = A - Y
dw = X @ dZ.T / m        # [[0.0577], [0.3167]]
db = dZ.sum() / m        # 0.0614
w, b = w - 0.1 * dw, b - 0.1 * db
```

One loop stays: the loop over the **steps** of gradient descent. Step 2 needs the weights from step 1, so the steps cannot run at the same
time.

## Broadcasting

In `w.T @ X + b`, a (1, 3) array meets a single number. NumPy stretches the number. This is **broadcasting**. The rule:

1. Write the shapes one above the other, aligned on the right. Fill missing places on the left with 1.
2. In each place, the sizes must be equal, or one of them must be 1.
3. A size of 1 is repeated to match the other.

| Shapes | Result | |
|---|---|---|
| (3, 4) and (1, 4) | (3, 4) | the row is repeated for each row |
| (3, 4) and (3, 1) | (3, 4) | the column is repeated for each column |
| (3, 4) and (4,) | (3, 4) | (4,) counts as (1, 4) |
| (3, 4) and (3,) | error | (3,) counts as (1, 3), and 3 is not 4 |

An example: the minutes that three people spent on three tasks. What percentage of each person's time went to each task?

```python
minutes = np.array([[30.0, 10, 20],     # reading
                    [10, 30, 20],       # writing
                    [10, 10, 60]])      # meetings
total = minutes.sum(axis=0, keepdims=True)    # shape (1, 3): [[50. 50. 100.]]
print(100 * minutes / total)                  # first column: 60 20 20
```

`axis=0` adds **down** the columns, so the axis 0 disappears. `axis=1` adds along the rows. With `keepdims=True` the axis stays with
size 1, and the result still fits the original array.

## The silent bug

Broadcasting never asks whether you meant it. Compare three perfect predictions with their targets:

```python
prediction = np.array([1.0, 2, 3])          # shape (3,)
target = np.array([[1.0], [2], [3]])        # shape (3, 1)
print(((prediction - target) ** 2).mean())  # 1.333..., but the true error is 0
```

The difference has the shape (3, 3): each prediction minus each target. There is no error message. The model then trains on a wrong cost.

Two habits prevent this:

- Use arrays with two axes, (1, m) or (n, 1), and not (m,).
- Write the shape down as a test: `assert prediction.shape == target.shape`.

## A correction for the slides

On C1_W2.pdf p. 33, the loop contains $dz^{(i)} = a^{(i)}(1 - a^{(i)})$. This is only the derivative of the sigmoid. The correct line is
$dz^{(i)} = a^{(i)} - y^{(i)}$, as on p. 24 and p. 38. The loop on p. 33 must also run to $m$, the number of examples, and not to $n$.

## Summary

- Vectorization replaces Python loops with operations on whole arrays. It is often hundreds of times faster.
- In this course, each column of X is one example: shape $(n_x, m)$. PyTorch uses rows.
- Logistic regression: $Z = w^T X + b$, $dZ = A - Y$, $dw = X dZ^T / m$, $db$ = mean of $dZ$.
- Broadcasting aligns shapes on the right. Sizes must be equal or 1.
- (m,) minus (m, 1) gives (m, m) without an error. Check shapes with `assert`.
