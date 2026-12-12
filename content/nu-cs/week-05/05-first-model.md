---
id: w05-05-first-model
title: "Training your first model: Celsius to Fahrenheit by gradient descent"
week: 5
order: 5
minutes: 45
objectives:
  - write the mean squared error loss for a one-feature linear model
  - derive the gradients of the loss with respect to w and b
  - implement gradient descent in NumPy and explain the learning rate and epochs
  - map the same steps onto the Keras code in the course notebook and onto PyTorch
sources:
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/celsius_to_fahrenheit.ipynb (training data, ML terminology, build a layer, compile with loss and optimizer, train, training statistics, predict)"}
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/Introduction to Machine Learning.pdf (the machine learning approach: training by trial)"}
verified: false
---
# Training your first model: Celsius to Fahrenheit by gradient descent

The course notebook trains a one-neuron Keras model on seven Celsius/Fahrenheit pairs, and the model finds
$F \approx 1.8\,C + 32$ by itself. Libraries hide the important part, so this lesson writes the training loop in NumPy.
Every neural network you will train, up to large language models, uses the same loop.

## The model and the loss

The model is one neuron with one input: $\hat y = w x + b$. Training must find good $w$ and $b$.

"Good" needs a number. The **mean squared error** (MSE) over $n$ examples is

$$L(w, b) = \frac{1}{n} \sum_{i=1}^{n} (\hat y_i - y_i)^2 = \frac{1}{n} \sum_{i=1}^{n} (w x_i + b - y_i)^2$$

Squaring makes every error positive and punishes large errors more than small ones. $L = 0$ means perfect predictions.

## Which way is downhill? The gradient

Picture $L$ as a landscape over the $(w, b)$ plane. The **gradient** points uphill, so we step the other way. With the error
$e_i = \hat y_i - y_i$, the chain rule gives

$$\frac{\partial L}{\partial w} = \frac{2}{n} \sum_i e_i\, x_i \qquad \frac{\partial L}{\partial b} = \frac{2}{n} \sum_i e_i$$

Read them intuitively. If predictions are too high on average ($e_i > 0$), both gradients are positive, and stepping against them
lowers $w$ and $b$.

## Gradient descent

```
 start with w = 0, b = 0
 repeat for each epoch:
     predictions  ŷ = w·x + b                      (forward pass)
     error        e = ŷ − y
     gradients    dw = 2·mean(e·x),  db = 2·mean(e)  (backward pass)
     update       w -= lr·dw,  b -= lr·db           (optimizer step)
```

```python
import numpy as np
c = np.array([-40, -10, 0, 8, 15, 22, 38], dtype=float)
f = np.array([-40, 14, 32, 46.4, 59, 71.6, 100.4])

w, b, lr = 0.0, 0.0, 0.001
for epoch in range(20_000):
    e = (w * c + b) - f
    w -= lr * 2 * np.mean(e * c)
    b -= lr * 2 * np.mean(e)
print(w, b)          # ≈ 1.8, ≈ 32.0
```

An **epoch** is one pass over all the training examples. Here each epoch is a single vectorised step, because the dataset is tiny.

## The learning rate

The learning rate `lr` sets the step size. It is the most important setting in training:

- **Too large**: each step overshoots the minimum. The loss grows and the numbers become `inf`, then `nan`. With this data,
  `lr = 0.01` reaches $w \approx -2.5 \times 10^{10}$ after only 10 epochs.
- **Too small**: the loss falls, but very slowly. `b` needs many more epochs than `w` (after 2 000 epochs, $w \approx 1.806$ but
  $b \approx 31.3$), because the inputs are large (up to 40)
  while the input for `b` is effectively 1.
- **Scaling the inputs** (last week's min-max or standardisation) gives every parameter a similar curvature. Then one learning
  rate suits all of them, and training converges much faster.

Plot the loss per epoch on a log scale (lesson w04-06). A healthy curve falls steeply, then flattens.

## The same loop in Keras and PyTorch

The notebook's Keras code does the same steps with names for each part:

| Step | Our NumPy | Keras (notebook) | PyTorch (2026 default) |
|---|---|---|---|
| model | `w*x + b` | `Dense(units=1, input_shape=[1])` | `nn.Linear(1, 1)` |
| loss | MSE by hand | `loss="mean_squared_error"` | `nn.MSELoss()` |
| optimizer | `w -= lr*dw` | `optimizer=Adam(0.1)` | `torch.optim.Adam(model.parameters(), 0.1)` |
| gradients | derived by hand | automatic | `loss.backward()` (autograd) |
| training | `for epoch ...` | `model.fit(c, f, epochs=500)` | an explicit loop: forward, loss, `backward`, `step`, `zero_grad` |
| inference | `w*38 + b` | `model.predict([38.0])` | `model(torch.tensor([[38.0]]))` |

**Adam** is a gradient-descent variant. It adapts the step size per parameter, which is why the notebook can use a large
learning rate (0.1) and few epochs without scaling the inputs. Autograd computes the gradients that we derived by hand, for any
model, however large.

## Summary

- Model $\hat y = wx + b$; loss MSE; gradients $\tfrac{2}{n}\sum e_i x_i$ and $\tfrac{2}{n}\sum e_i$.
- Gradient descent repeats: forward pass, error, gradients, update.
- An epoch is one pass over the data. The learning rate sets the step: too large diverges, too small crawls. Scaling inputs helps.
- Keras `fit` and the PyTorch loop do the same steps, with autograd and optimizers such as Adam.
