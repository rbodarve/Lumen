---
id: w10-03-normal-equation
title: "The normal equation: least squares in one step, and when it breaks"
week: 10
order: 3
minutes: 45
objectives:
  - derive the normal equation XᵀXθ = Xᵀy from "the residuals are perpendicular to the columns of X"
  - solve it with np.linalg.solve or lstsq rather than an explicit inverse
  - recognise a singular XᵀX (perfectly collinear predictors) and what pinv does about it
  - reproduce the pie-sales coefficients without scikit-learn
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_normal_equation/jeepney_fare_normal_equation.ipynb"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_normal_equation/pie_sales_normal_equation.ipynb"}
verified: false
---
# The normal equation: least squares in one step, and when it breaks

Lesson 2 ended with a claim: the best θ satisfies `XᵀXθ = Xᵀy`. This lesson shows why, uses it on the pie data, and then looks at
the course's jeepney example, where it quietly goes wrong.

## Where it comes from

We want θ that minimises the sum of squared errors

```
SSE(θ) = ‖y − Xθ‖² = (y − Xθ)ᵀ(y − Xθ)
```

Take the gradient with respect to θ and set it to zero:

```
∇SSE = −2Xᵀ(y − Xθ) = 0     ⟹     XᵀX θ = Xᵀy
```

That system is the **normal equation**. The name has a geometric meaning: `Xᵀ(y − Xθ) = 0` says the residual vector is
perpendicular ("normal") to every column of X. The fitted values `Xθ` are the orthogonal projection of y onto the space the columns
of X can reach. No other combination of the columns gets closer to y.

The first row of that condition, from the ones column, says Σ residuals = 0. So any least-squares fit with an intercept has
residuals that average to zero.

When `XᵀX` is invertible, the solution is

```
θ = (XᵀX)⁻¹ Xᵀy
```

## The pie data in one step

```python
import numpy as np

Xb = np.c_[np.ones(len(X)), X]                  # 15 × 3
theta = np.linalg.solve(Xb.T @ Xb, Xb.T @ y)
theta                                           # [306.53, -24.98, 74.13]
```

These are exactly lesson 1's coefficients. `LinearRegression` gets the same numbers. Internally, scikit-learn uses a least-squares
solver rather than an explicit inverse.

## Inverse, solve, lstsq or pinv?

The formula has `(XᵀX)⁻¹`, but numerical code almost never computes an inverse.

| Call | What it does | When to use |
|---|---|---|
| `np.linalg.inv(XᵀX) @ Xᵀy` | Builds the inverse, then multiplies | Avoid: slower, less accurate, and it may not warn |
| `np.linalg.solve(XᵀX, Xᵀy)` | Solves the system directly | Fine when XᵀX is well conditioned |
| `np.linalg.lstsq(Xb, y)` | Works on X itself, never forms XᵀX | Safest default |
| `np.linalg.pinv(Xb) @ y` | Pseudo-inverse via SVD | Handles singular cases (below) |

Why avoid forming `XᵀX` at all? Its **condition number** is the square of X's. For the pie data, `cond(Xb)` is about 72 and
`cond(XᵀX)` about 5 206. A larger condition number means rounding errors get amplified more. Week 8 saw the same effect with the
sums formula when x was near 10⁸.

## When XᵀX is singular: the jeepney example

The course's jeepney notebook builds a toy dataset:

| fuel price | water price | fare |
|---|---|---|
| 1 | 5 | 2 |
| 2 | 4 | 4 |
| 3 | 3 | 5 |
| 4 | 2 | 4 |
| 5 | 1 | 5 |

Look at the two predictors: **water = 6 − fuel** in every row. The water column carries no information that the ones column and the
fuel column do not already carry. The design matrix has 3 columns but rank 2, so `XᵀX` is singular. Its determinant should be 0;
NumPy computes −5.3 × 10⁻¹³, a rounding-error zero.

Infinitely many θ now give the same best fit. You can move weight between "fuel", "water" and the intercept along the direction
(−6, 1, 1) without changing any prediction. Different solvers then return different answers:

| Method | θ (b, fuel, water) | Fitted fares | SSE |
|---|---|---|---|
| `pinv(XᵀX) @ Xᵀy` (the notebook) | (0.21, 0.93, 0.33) | 2.8, 3.4, 4.0, 4.6, 5.2 | 2.4 |
| `np.linalg.solve` | (3.70, 0.35, −0.25) | 2.8, 3.4, 4.0, 4.6, 5.2 | 2.4 |
| `np.linalg.inv` | (6.75, −0.875, 0.375) | 7.75, 6.5, 5.25, 4.0, 2.75 | 44.4 |

Three lessons sit in that table:

1. **No error was raised.** `inv` and `solve` did not complain, because rounding made the matrix "almost" invertible.
2. **`inv` produced a wrong fit,** not just different coefficients: its SSE is 44.4 against the best 2.4.
3. **pinv picks one sensible answer:** the θ with the smallest length among all best fits. The notebook used `pinv` and got a
   correct fit, with the prediction 2.8 at (fuel 1, water 5). But its individual coefficients mean nothing: "fuel adds 0.93" is
   an arbitrary split.

`np.linalg.lstsq` reports the rank (2 here, not 3). Check it, and you catch the problem.

The fix is in the data, not the solver: drop one of the duplicated predictors, or regularise (ridge, from week 8), which makes
`XᵀX + λI` invertible.

## Cost

Solving the normal equation costs roughly O(np²) to form `XᵀX` plus O(p³) to solve it. With 5 000 rows on this machine, it takes
about 0.04 s for 100 features, 0.1 s for 1 000 and 1 s for 3 000. That is fast for the tabular problems in this course. Gradient
descent, lessons 5-6, matters when p is huge, when the data does not fit in memory, or when the model is not linear at all.
