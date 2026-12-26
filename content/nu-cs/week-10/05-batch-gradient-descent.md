---
id: w10-05-batch-gradient-descent
title: "Batch gradient descent for many features: vectorised, and why scaling matters"
week: 10
order: 5
minutes: 45
objectives:
  - write the batch gradient of the MSE for p features as one matrix expression
  - explain why the course's settings (learning rate 0.001, 2 000 epochs) stop far from the answer on the pie data
  - relate the largest usable learning rate to the curvature of the loss
  - standardise features, run gradient descent, and convert the coefficients back to original units
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_gradient_descent/pie_sales_gradient_descent.ipynb (step 3: predicted_y, loss, dldw, dldb, gradient_descent)"}
verified: false
---
# Batch gradient descent for many features: vectorised, and why scaling matters

Week 7 ran gradient descent for one slope and one intercept. The course's next notebook does the same for the two pie predictors,
then compares with scikit-learn's `SGDRegressor`. This lesson writes the general version in a few lines of NumPy. Then it
looks hard at the notebook's result, which is far from the normal-equation answer of lesson 3.

## The gradient for p features

The loss is the mean squared error over all n rows:

```
L(w, b) = (1/n) Σ (ŷᵢ − yᵢ)²,     ŷ = Xw + b
```

Its partial derivatives, written with the residual vector `r = ŷ − y`, are

```
∂L/∂w = (2/n) Xᵀ r          (a vector, one entry per feature)
∂L/∂b = (2/n) Σ rᵢ
```

The notebook computes these with Python loops over rows. NumPy does all rows at once:

```python
def batch_gd(X, y, lr, epochs, seed=0):
    rng = np.random.default_rng(seed)
    w, b = rng.standard_normal(X.shape[1]), 0.0
    history = []
    for _ in range(epochs):
        r = X @ w + b - y
        history.append(np.mean(r ** 2))
        w -= lr * 2 * X.T @ r / len(y)
        b -= lr * 2 * r.mean()
    return w, b, history
```

"Batch" means every update uses **all** rows. Each epoch is one step.

## The notebook's settings on the pie data

The notebook starts from random weights and intercept 0, then runs 2 000 epochs with learning rate 0.001. Here is what that gives,
next to the exact answer:

| Run | price | advertising | intercept | MSE |
|---|---|---|---|---|
| lr 0.001, 2 000 epochs | −0.54 | 105.49 | 31.63 | 2 829 |
| lr 0.001, 100 000 epochs | −23.26 | 79.63 | 275.74 | 1 813 |
| Normal equation (exact) | −24.98 | 74.13 | 306.53 | 1 802 |

After 2 000 epochs, the price coefficient is almost zero. Read naively, the model says price does not matter. The loss curve
looks flat, because the MSE dropped from about 163 000 to 2 829 and further gains look tiny on that scale. Reaching within 1% of the
best MSE takes 88 722 epochs at this learning rate. Different random seeds give nearly the same numbers, so this is not bad luck.

## Why so slow: a long, narrow valley

Gradient descent moves fastest along steep directions and slowest along flat ones. The steepness in each direction is set by the
eigenvalues of `XᵀX/n` (with the ones column). For the raw pie data they are about **57.9, 0.44 and 0.011**. That is a valley about
5 200 times steeper one way than another.

- The learning rate must be small enough for the **steepest** direction, or the steps overshoot and grow. Gradient descent on this
  loss converges only if `lr < 1/λ_max`, which is about 1/57.9 ≈ 0.0173. In a check, lr 0.017 converged and lr 0.0175 made the
  weights grow without limit.
- With that small step, progress along the **flattest** direction is crawling. That direction is almost entirely the intercept
  (its eigenvector is about −0.98 on b). So after 2 000 epochs the intercept is still 31.63 instead of 306.53, and the slopes have
  bent to make up the difference.

Even the best safe learning rate, 0.017, needs 5 218 epochs to get within 1%.

## The fix: standardise the features

Standardising each feature (subtract its mean, divide by its standard deviation) makes the valley round. The eigenvalues of the
scaled `XᵀX/n` become about **0.97, 1.00 and 1.03**.

```python
from sklearn.preprocessing import StandardScaler
sc = StandardScaler().fit(X)
Xs = sc.transform(X)
w, b, hist = batch_gd(Xs, y, lr=0.1, epochs=200)
# w ≈ [-28.27, 35.00], b ≈ 399.33, MSE ≈ 1802.2
```

At lr 0.1 the MSE is within 1% after **21 epochs** instead of 88 722. The safe range also widens: now `lr < 1/1.03 ≈ 0.97`.

The scaled coefficients answer a different question: "pies per **one standard deviation** of price". The intercept 399.33 is the
mean of y, because scaled features average zero. To get back to original units:

```
w_original = w_scaled / std         → [-24.98, 74.13]
b_original = b − Σ w_original · mean → 306.53
```

These match the normal equation exactly. Scaling changes the path, not the destination.

## Checklist for gradient descent on linear models

1. Standardise features first, using statistics from the training data only (week 6's pipeline lesson).
2. Plot the loss on a **log** scale; a "flat" linear plot can hide a long slow tail.
3. Compare with a closed-form solution when one exists; for linear regression it always does.
4. If the loss grows, the learning rate is too large; halve it.
