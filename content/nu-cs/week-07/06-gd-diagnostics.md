---
id: w07-06-gd-diagnostics
title: "Gradient descent diagnostics: the cost surface, cost curves and stopping rules"
week: 7
order: 6
minutes: 40
objectives:
  - picture the MSE cost of linear regression as a bowl over the (m, b) plane, and gradient descent as a walk down it
  - record and read a cost curve to tell convergence, slow progress and divergence apart
  - replace a fixed epoch count with a stopping rule based on the change in cost or the gradient size
  - explain why feature scaling turns a long, narrow valley into a round bowl
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/gradient_descent/Linear Regression using Gradient Descent.ipynb (loss function, understanding gradient descent: the valley analogy, implementing the model)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/implementation/gradient_descent/Linear Regression using Gradient Descent copy.ipynb (the same model on another dataset)"}
verified: false
---
# Gradient descent diagnostics: the cost surface, cost curves and stopping rules

The notebook explains gradient descent with a person walking down into a valley in the dark, feeling the slope underfoot. Last
lesson showed that such a walker can stop long before the bottom without noticing. This lesson gives you the instruments to notice.

## The cost surface is a bowl

For linear regression, the MSE $E(m, b)$ is a quadratic function of the two parameters. Over the $(m, b)$ plane it forms a **bowl**
(a convex surface) with a single lowest point:

```
 contour view of E(m, b)                 each step of gradient descent
                                          moves perpendicular to the contour
   b ▲      ___________                   lines, downhill
     │    /  _______   \
     │   |  /  ___  \   |      ✱ start (0, 0)
     │   |  |  (•) |   |       • minimum (0.6, 2.2)
     │    \  \_____/   /
     │     \_________/
     └──────────────────► m
```

Because the bowl has one minimum and no other dips, gradient descent with a small enough learning rate always reaches it. (Neural
networks have far bumpier surfaces. The same tools still apply, but their guarantees do not.)

When the contours are long, thin ellipses, the walker zig-zags across the narrow valley and crawls along its floor. That is the
"m moves fast, b creeps" behaviour of last lesson. **Scaling the feature** (standardising $x$) makes the contours rounder, so the
gradient points almost straight at the minimum (lesson w05-05, exercise 2).

## Record the cost

Store the cost at every epoch and plot it:

```python
import matplotlib.pyplot as plt

costs = []
for epoch in range(epochs):
    y_pred = m * X + b
    costs.append(np.mean((y - y_pred) ** 2))
    ...                                    # gradients and updates as before
plt.plot(costs); plt.yscale("log"); plt.xlabel("epoch"); plt.ylabel("MSE")
```

How to read the curve:

| Shape | Meaning | Action |
|---|---|---|
| falls steeply, then **flat** | converged | done |
| still falling clearly at the end | not converged | more epochs, a larger L, or scale the features |
| **rises**, or jumps up and down | L too large: diverging or oscillating | reduce L (by 3× or 10×) |
| flat from the start | L far too small, or a bug (for example, gradients not applied) | check the code, then raise L |

The log scale matters. On a linear axis, the early drop dwarfs everything, and a curve that is still falling slowly *looks* flat.

## Stop on a rule, not a fixed count

A fixed number of epochs is either wasteful or too short. Stop when progress becomes negligible instead:

```python
for epoch in range(max_epochs):
    ...
    if len(costs) >= 2 and abs(costs[-2] - costs[-1]) < tol * costs[-2]:     # relative change in cost below tol
        break
```

Common rules:

- the **relative change in cost** falls below a tolerance (e.g. $10^{-9}$);
- the **gradient size** $\sqrt{D_m^2 + D_b^2}$ falls below a tolerance; at the minimum the gradient is zero;
- always keep a `max_epochs` cap, so that a diverging run cannot loop forever.

scikit-learn's iterative models use the same idea through their `tol` and `max_iter` arguments.

## Check against a known answer

For linear regression a closed-form solution exists (next week). Whenever you write your own optimiser, test it on a problem whose
answer you know: `np.polyfit(X, y, 1)` or `sklearn.linear_model.LinearRegression`. Agreement to several decimals means that the
gradients and updates are right. Then you can trust the same code on problems without a closed form.

## Summary

- Linear-regression MSE is a convex bowl over (m, b): one minimum, reached by gradient descent with a suitable L.
- Narrow, elongated valleys cause zig-zagging and slow progress; feature scaling rounds them out.
- Plot the cost per epoch on a log scale: flat = converged, still falling = continue, rising or jumping = L too large.
- Stop on a rule (relative cost change or gradient size below tol) with a max_epochs cap.
- Validate a hand-written optimiser against a closed-form fit before trusting it.
