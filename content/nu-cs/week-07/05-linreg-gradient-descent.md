---
id: w07-05-linreg-gradient-descent
title: "Simple linear regression by gradient descent: the jeepney fare model"
week: 7
order: 5
minutes: 40
objectives:
  - set up simple linear regression with slope m and intercept b, and its MSE cost
  - derive and read the notebook's gradient formulas D_m and D_b
  - run the notebook's gradient-descent loop and explain why its default settings stop far from the best line
  - fix the run by changing the learning rate and the number of epochs, and confirm the result
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/gradient_descent/jeepney_fare_example/jeepney_fare_with_gradient_descent.ipynb (create the dataset, plot, create the model with gradient descent)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/jeepney_fare_example/jeepney_fare.ipynb (fuel price vs fare)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/gradient_descent/Linear Regression using Gradient Descent.ipynb (loss function, the gradient descent algorithm)"}
verified: false
---
# Simple linear regression by gradient descent: the jeepney fare model

Week 5 trained $\hat y = wx + b$ on Celsius and Fahrenheit. This week's notebooks do the same for a question closer to home: how
does the **jeepney fare** depend on the **fuel price**? The method is identical. This lesson focuses on the notebook's own code,
because its default settings hide an instructive problem.

## The model and the cost

**Simple** linear regression has one feature $x$ and predicts

$$\hat y = m x + b$$

where $m$ is the **slope** (how much the fare rises per unit of fuel price) and $b$ the **intercept** (the fare at fuel price 0, often
not meaningful by itself). The notebook's toy data, in made-up units:

```
 fuel price x:  1  2  3  4  5
 fare y:        2  4  5  4  5
```

The cost is the mean squared error over the $n$ points:

$$E(m, b) = \frac{1}{n} \sum_{i=1}^{n} \big(y_i - (m x_i + b)\big)^2$$

## The notebook's gradients

The chain rule gives (the notebook writes the error as $y - \hat y$, so a minus sign appears in front):

$$D_m = \frac{\partial E}{\partial m} = -\frac{2}{n} \sum_i x_i\,(y_i - \hat y_i) \qquad D_b = \frac{\partial E}{\partial b} = -\frac{2}{n} \sum_i (y_i - \hat y_i)$$

These are the same formulas as week 5's, with $e_i = \hat y_i - y_i$ written the other way round. The update is
$m \leftarrow m - L \cdot D_m$ and $b \leftarrow b - L \cdot D_b$, with learning rate $L$.

## The notebook's loop, and what it really returns

```python
import numpy as np
X = np.array([1, 2, 3, 4, 5], dtype=float)
y = np.array([2, 4, 5, 4, 5], dtype=float)

m, b = 0.0, 0.0
L, epochs, n = 0.0001, 1000, len(X)     # the notebook's settings
for _ in range(epochs):
    y_pred = m * X + b
    D_m = (-2 / n) * np.sum(X * (y - y_pred))
    D_b = (-2 / n) * np.sum(y - y_pred)
    m -= L * D_m
    b -= L * D_b
print(m, b)          # ≈ 1.00, 0.34
```

The best straight line through these points is $m = 0.6$, $b = 2.2$ (next week derives it exactly). After 1 000 epochs the notebook's
run is still far away: the slope is too steep and the intercept far too low. The loop is correct, but **training stopped long before
it converged**. With $L = 0.0001$ the steps are tiny. The slope's gradient is larger (it is multiplied by $x$), so $m$ shoots up
first, and $b$ creeps up very slowly.

| L | epochs | m | b |
|---|---|---|---|
| 0.0001 | 1 000 | 1.00 | 0.34 |
| 0.01 | 1 000 | 0.62 | 2.14 |
| 0.01 | 10 000 | 0.60 | 2.20 |
| 0.05 | 2 000 | 0.60 | 2.20 |

A plot of the fitted line over the points would look plausible even for the first row. Only a check reveals the problem: the cost
curve (lesson 6), or a comparison with a closed-form fit such as `np.polyfit(X, y, 1)`, which returns `[0.6, 2.2]`.

## Interpreting the model

With $m = 0.6$ and $b = 2.2$: each unit increase in fuel price raises the predicted fare by 0.6 units. A prediction for $x = 6$ is
$0.6 \cdot 6 + 2.2 = 5.8$. That is an **extrapolation** beyond the data (x went up to 5), so trust it less. Five points also cannot
support strong conclusions. Real fare-setting involves regulation, not only fuel cost.

## Summary

- Simple linear regression: $\hat y = mx + b$, cost = MSE.
- Gradients: $D_m = -\tfrac{2}{n}\sum x_i (y_i - \hat y_i)$, $D_b = -\tfrac{2}{n}\sum (y_i - \hat y_i)$; update against them.
- The notebook's $L = 0.0001$ with 1 000 epochs stops at m ≈ 1.00, b ≈ 0.34, far from the best fit m = 0.6, b = 2.2.
- A correct loop can still return a bad model if it stops too early. Always check convergence.
