---
id: w08-03-r-squared
title: "The coefficient of determination, R²"
week: 8
order: 3
minutes: 35
objectives:
  - compute SST, SSE and SSR, and R² = 1 − SSE/SST
  - interpret R² as the fraction of variation in y explained by the model
  - explain why R² on test data can be negative, and why a high R² does not prove a good model
  - relate R² to the correlation coefficient in simple linear regression
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/Coefficient of Determination.pdf (R-squared, sum of squares error, sum of squares total, the 60% example)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/company_profit_example/company_profit.ipynb (r2_score)"}
verified: false
---
# The coefficient of determination, R²

RMSE says how far off predictions are, in the units of y. It does not say whether that is good. An RMSE of 0.7 is excellent if y
varies by hundreds and poor if y barely varies. **R²** answers a relative question: *how much better is the model than always
predicting the mean?*

## Three sums of squares

| Sum | Formula | Measures | Jeepney |
|---|---|---|---|
| **SST** (total) | $\sum (y_i - \bar y)^2$ | how much y varies at all: the error of predicting $\bar y$ every time | 6.0 |
| **SSE** (error, residual) | $\sum (y_i - \hat y_i)^2$ | the variation the model leaves **unexplained** | 2.4 |
| **SSR** (regression) | $\sum (\hat y_i - \bar y)^2$ | the variation the model **explains** | 3.6 |

For the jeepney data, $\bar y = 4$, so SST $= (2-4)^2 + 0 + 1 + 0 + 1 = 6$. For least squares with an intercept, evaluated on the
training data, **SST = SSR + SSE** (6.0 = 3.6 + 2.4).

## R²

$$R^2 = 1 - \frac{\text{SSE}}{\text{SST}} \qquad \text{jeepney: } 1 - \frac{2.4}{6.0} = 0.6$$

Interpretation, as on the slides: *the fuel price accounts for 60% of the variation in the jeepney fare*. The other 40% comes from
things the model does not see, or from noise.

- R² = 1: every point is on the line (SSE = 0).
- R² = 0: the model is no better than predicting the mean.
- On training data with least squares and an intercept, R² lies between 0 and 1.

```python
from sklearn.metrics import r2_score
r2_score(y_test, y_pred)          # every scikit-learn regressor's .score(X, y) also returns R²
```

## R² can be negative

On **test** data, or for a model not fitted by least squares, SSE can exceed SST: the model predicts worse than the plain mean of
the test targets. Then $R^2 < 0$. A negative test R² is a strong warning sign. It usually means severe overfitting, or a model
trained on data unlike the test data.

## R² and correlation

In simple linear regression, R² equals the square of the **Pearson correlation** $r$ between x and y. For the jeepney data
$r \approx 0.775$ and $r^2 = 0.6$. The sign of $r$ gives the direction of the relation (it matches the slope's sign). R² loses the sign.

## What R² does not tell you

- **Whether the model is right.** A straight line through clearly curved data can have R² = 0.9 and still have a systematic
  pattern in the residual plot (lesson 2). Always look at the residuals.
- **Whether it will generalise.** Adding features never lowers training R² (lesson 6), even useless ones. Judge on test data, or
  use **adjusted R²**, which penalises extra predictors.
- **Whether the effect is large or important.** With huge datasets, a tiny R² can still reflect a real, useful relation. In noisy
  fields (human behaviour), an R² of 0.3 can be good; in physics, 0.99 can be poor.
- **Causation.** As with the slope, R² measures association.

## Summary

- SST = total variation of y; SSE = unexplained; SSR = explained. On training data (least squares with intercept), SST = SSR + SSE.
- R² = 1 − SSE/SST: the fraction of variation explained. Jeepney: 1 − 2.4/6 = 0.6.
- R² = 0 means no better than predicting the mean; a negative R² means worse, and on test data it signals trouble.
- In simple regression, R² = r². R² does not prove the model is correct, general or causal.
