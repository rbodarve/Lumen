---
id: w09-02-comparing-models
title: "Comparing candidate regression models: OLS summaries, adjusted R² and held-out error"
week: 9
order: 2
minutes: 45
objectives:
  - enumerate candidate models from subsets of predictors, as the delivery-time notebook does
  - "read a statsmodels OLS summary: coefficients, standard errors, p-values, R² and adjusted R²"
  - explain why comparing models on their training data favours the biggest model
  - choose a model with adjusted R² or cross-validated error, preferring the simpler model when scores are close
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/delivery_time_example/deliverytime.ipynb (building different regression models 1-7, statsmodels OLS summary, R squared)"}
verified: false
---
# Comparing candidate regression models: OLS summaries, adjusted R² and held-out error

With three possible predictors there are seven non-empty subsets. The delivery-time notebook fits all seven (miles alone, deliveries alone,
gas alone, the three pairs, and all three) and compares them. This lesson covers the tools for that comparison, and one trap in it.

## Fitting with statsmodels

scikit-learn is built for prediction. **statsmodels** is built for statistical inference: it reports uncertainty for every coefficient.

```python
import statsmodels.api as sm
X = sm.add_constant(df[["miles", "deliveries"]])    # statsmodels does NOT add an intercept by itself
ols = sm.OLS(df["travel_time"], X).fit()
print(ols.summary())
ols.params, ols.bse, ols.pvalues, ols.rsquared, ols.rsquared_adj
```

Forgetting `add_constant` silently fits a line through the origin, a common bug. (The notebook also passes the constant column to
scikit-learn. That is harmless, because `LinearRegression` fits its own intercept and gives the constant column a weight of 0.)

## Reading the summary

| Part | Meaning |
|---|---|
| `coef` | the fitted weight, as in `coef_` |
| `std err` | how much that weight would vary across different samples of the same size |
| `t`, `P>|t|` | a test of "this weight is really 0, given the other predictors". A small p means the predictor adds information **beyond the others in the model** |
| `[0.025 0.975]` | a 95% confidence interval for the weight |
| `R-squared`, `Adj. R-squared` | fit on the training data (lessons w08-03 and w08-06) |

Multicollinearity shows up here. With both miles and deliveries in the model, each one's standard error grows, and both p-values can be
large, even though each predictor alone is clearly significant. Together they explain travel time well, but the data cannot tell *which*
of the two deserves the credit.

## The trap: judging models on their training data

The notebook tests each model "using the same input data" it was trained on. On training data, adding a predictor to a model can never
lower its R² (lesson w08-06). So this comparison always favours the biggest model, even when the extra predictor (here, gas price) is
useless. Better measures:

- **Adjusted R²** penalises extra predictors. It is cheap and works on training data.
- **Cross-validated error** (lesson w07-02) measures what we actually care about: error on new data.

```python
from itertools import combinations
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import LinearRegression

cols = ["miles", "deliveries", "gas"]
for k in range(1, 4):
    for subset in combinations(cols, k):
        scores = cross_val_score(LinearRegression(), df[list(subset)], df["travel_time"],
                                 cv=5, scoring="neg_root_mean_squared_error")
        print(subset, round(-scores.mean(), 3))
```

scikit-learn's scorers follow "higher is better", so error metrics come negated (`neg_...`). Flip the sign to read them.

On simulated delivery data (60 trips; travel time depends on miles and deliveries, not on gas; deliveries ≈ miles / 20):

| predictors | training R² | 5-fold CV RMSE |
|---|---|---|
| miles | 0.919 | 0.350 |
| deliveries | 0.843 | 0.500 |
| gas | 0.008 | 1.246 |
| miles, deliveries | 0.926 | **0.341** |
| miles, gas | 0.919 | 0.353 |
| deliveries, gas | 0.843 | 0.509 |
| miles, deliveries, gas | **0.926** (highest) | 0.343 |

Training R² ranks the three-predictor model first, although gas is pure noise. Cross-validation ranks miles + deliveries first. Miles
alone is within about 0.01 of it, which makes it a strong candidate on simplicity. In the same data, the standard error of the miles
coefficient grows from 0.003 (alone) to 0.008 (with deliveries): the multicollinearity effect described above.

## Choosing

1. Prefer models whose cross-validated error (or adjusted R²) is near the best.
2. Among those, choose the **simplest**: fewer predictors are cheaper to collect, easier to explain, and less fragile. If the miles-only
   model is within noise of miles + deliveries, miles alone may be the better choice.
3. Avoid sets of highly correlated predictors when you need to interpret the coefficients.

Trying all subsets works for a handful of predictors. With $p$ predictors there are $2^p - 1$ subsets, more than a million for $p = 20$. For
many predictors, use regularisation (lasso, lesson w08-05) or step-wise selection instead.

## Summary

- Candidate models = subsets of predictors; there are 2ᵖ − 1 of them.
- statsmodels `OLS(y, sm.add_constant(X)).fit().summary()` reports coefficients with standard errors, p-values and confidence intervals.
- A coefficient's p-value tests its contribution *given the other predictors*; multicollinearity inflates standard errors.
- Training R² always favours the largest model; compare with adjusted R² or cross-validated RMSE (`scoring="neg_root_mean_squared_error"`).
- When scores are close, choose the simpler model.
