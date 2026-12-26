---
id: w08-01-least-squares-line
title: "The least-squares regression line in closed form"
week: 8
order: 1
minutes: 40
objectives:
  - name the independent and dependent variables of a regression problem
  - compute the slope and intercept of the least-squares line from the sums Σx, Σy, Σxy and Σx²
  - explain where the formulas come from (setting the gradients to zero)
  - use the line to predict, and interpret the slope
sources:
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/Simple Linear Regression (new).pdf (classification vs regression, independent and dependent variables, types of linear regression, the regression line, intuition, regression equation, slope and intercept, prediction)"}
  - {id: nu-ccmaclrl, scope: "3 - Simple Linear Regression/Simple Linear Regression (old).pdf (the same example)"}
verified: false
---
# The least-squares regression line in closed form

Last week gradient descent *walked* towards the best line for the jeepney data. For simple linear regression there is a shortcut:
a formula that gives the best slope and intercept directly. The course slides compute it by hand from four sums.

## Variables and types of regression

- The **independent variable** $x$ (the predictor, the feature) is what we use to predict: the fuel price.
- The **dependent variable** $y$ (the response, the target) is what we predict: the jeepney fare.

The course's TV advertising notebook (lesson 4) swaps these two names in its introduction. The definitions above are the correct ones.

| Type | Predictors | Example from the slides |
|---|---|---|
| **simple** linear regression | one | crop yield from rainfall |
| **multiple** linear regression | several | house price from location, bedrooms and area |
| **polynomial** regression | powers of a predictor | curved trends (lesson 5) |

Regression predicts a **continuous** value; classification predicts a class (week 6). Regression finds a best-fit *line*, while
classification finds a decision *boundary*.

## The formulas

The **least-squares** line is the one with the smallest sum of squared errors (SSE). For $n$ points, its slope and intercept are

$$m = \frac{n\sum xy - \sum x \sum y}{n \sum x^2 - \left(\sum x\right)^2} \qquad b = \frac{\sum y - m \sum x}{n} = \bar y - m\,\bar x$$

The second form shows a useful fact: **the line always passes through the point of means** $(\bar x, \bar y)$.

## The jeepney data by hand

| x | y | xy | x² |
|---|---|---|---|
| 1 | 2 | 2 | 1 |
| 2 | 4 | 8 | 4 |
| 3 | 5 | 15 | 9 |
| 4 | 4 | 16 | 16 |
| 5 | 5 | 25 | 25 |
| **Σx = 15** | **Σy = 20** | **Σxy = 66** | **Σx² = 55** |

$$m = \frac{5 \cdot 66 - 15 \cdot 20}{5 \cdot 55 - 15^2} = \frac{330 - 300}{275 - 225} = \frac{30}{50} = 0.6 \qquad b = \frac{20 - 0.6 \cdot 15}{5} = \frac{11}{5} = 2.2$$

These are exactly the values that gradient descent reached after enough epochs, and that `np.polyfit(x, y, 1)` returns. The
predictions are $\hat y = 0.6x + 2.2$: 2.8, 3.4, 4.0, 4.6 and 5.2.

## Where the formulas come from

The SSE $\sum (y_i - m x_i - b)^2$ is a bowl in $(m, b)$ (lesson w07-06). At its lowest point both partial derivatives are zero:

$$\frac{\partial}{\partial b}: \sum (y_i - m x_i - b) = 0 \qquad \frac{\partial}{\partial m}: \sum x_i (y_i - m x_i - b) = 0$$

These are two linear equations in two unknowns (the **normal equations**). Solving them gives the formulas above. Gradient descent
searches for the same point step by step. The closed form jumps there in one calculation.

Why learn gradient descent at all, then? The closed form exists for linear regression with squared error, and week 10 extends it
to many features with matrices. Most other models (logistic regression, neural networks) have **no** closed form, so the iterative
method is the general tool.

## A more stable way to write the slope

The same slope can be written with deviations from the means:

$$m = \frac{\sum (x_i - \bar x)(y_i - \bar y)}{\sum (x_i - \bar x)^2} = \frac{\operatorname{cov}(x, y)}{\operatorname{var}(x)}$$

It gives the same 0.6 here. With large numbers (for example, years like 2024 or prices in the millions), the sums-of-products form
subtracts two huge, nearly equal numbers and loses precision. Shift the jeepney x values to $10^8 + 0, \dots, 10^8 + 4$ (the
slope is still 0.6): the sums form returns 0.469 in float64, while the deviation form still returns 0.6. Libraries use stable methods
internally.

## Interpreting the line

- **Slope** 0.6: each extra unit of fuel price goes with 0.6 more units of fare, on average.
- **Intercept** 2.2: the predicted fare when the fuel price is 0. That lies outside the data (x from 1 to 5), so it is not a
  meaningful prediction, only the height that makes the line fit.
- A regression line shows **association**, not causation. Here the causal story is plausible, but the line alone does not prove it.

## Summary

- x is the independent variable (predictor); y is the dependent variable (target).
- Least squares: $m = \dfrac{n\Sigma xy - \Sigma x \Sigma y}{n\Sigma x^2 - (\Sigma x)^2}$, $b = \bar y - m\bar x$; the line passes through $(\bar x, \bar y)$.
- Jeepney data: Σx = 15, Σy = 20, Σxy = 66, Σx² = 55 → m = 0.6, b = 2.2.
- The formulas come from setting both gradients of the SSE to zero; gradient descent finds the same point iteratively.
- Prefer the deviation form cov/var for numerical stability.
