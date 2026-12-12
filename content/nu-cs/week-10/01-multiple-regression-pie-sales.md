---
id: w10-01-multiple-regression-pie-sales
title: "Multiple linear regression on pie sales: fitting, reading and testing the model"
week: 10
order: 1
minutes: 40
objectives:
  - fit a regression with two predictors in scikit-learn and in statsmodels
  - interpret each slope as "holding the other predictor fixed"
  - read R², adjusted R², the F-test and the coefficient p-values from an OLS summary
  - picture a two-predictor model as a plane through 3-D data
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/pie_sales_example/pie_sales.ipynb (steps 1-4: data, EDA, building the model, R², F-test, 3-D plot)"}
verified: false
---
# Multiple linear regression on pie sales: fitting, reading and testing the model

Week 8 fitted a line with one predictor. Real outcomes usually depend on several things at once. The course's pie-sales notebook asks
a small business question: how do the **price** of a pie and the weekly **advertising** spend (both in dollars, advertising in
hundreds) drive the number of pies sold? The data has 15 weeks. This lesson fits the model, reads it, and tests it.

## The model

With `p` predictors, multiple linear regression predicts

```
ŷ = b + m₁x₁ + m₂x₂ + … + m_p x_p
```

Each `mᵢ` is a slope and `b` is the intercept. With two predictors the model is a **plane** above the (price, advertising) floor. The
notebook's step 4 draws that plane in 3-D, with the 15 weeks as dots above and below it. The residuals are the vertical gaps.

## Fitting it

```python
import pandas as pd
from sklearn.linear_model import LinearRegression

df = pd.read_csv("data.csv", index_col="week")      # columns: pie_sales, price, advertising
X = df[["price", "advertising"]]
y = df["pie_sales"]

model = LinearRegression().fit(X, y)
print(model.intercept_, model.coef_)    # 306.53  [-24.98  74.13]
```

So the fitted model is

```
pie_sales ≈ 306.53 − 24.98·price + 74.13·advertising
```

## Reading the coefficients

- **Price, −24.98:** raise the price by $1 **while advertising stays the same**, and the model expects about 25 fewer pies a week.
- **Advertising, +74.13:** add one unit ($100) of advertising **at the same price**, and the model expects about 74 more pies.
- **Intercept, 306.53:** the prediction at price 0 and advertising 0. Nobody sells free pies with no advertising, and no week in the
  data is near that point. Treat the intercept as the plane's anchor, not as a business fact.

The phrase "holding the other fixed" is the whole point of multiple regression. Here the two predictors barely correlate (r = 0.03),
so the one-predictor slopes are close: price alone gives −24.03 and advertising alone gives 72.31. Week 9's lesson on
multicollinearity showed what happens when predictors move together: then the single and joint slopes can differ a lot.

## Predicting

```python
model.predict(pd.DataFrame({"price": [7.0, 5.5], "advertising": [2.7, 3.3]}))
# array([331.85, 413.80])
```

Pass a DataFrame with the same column names you trained on. A bare list also works, but scikit-learn then warns that the feature
names are missing.

## The statistics: statsmodels

The notebook also fits the model with statsmodels, which adds a constant column and reports tests:

```python
import statsmodels.api as sm
ols = sm.OLS(y, sm.add_constant(X)).fit()
print(ols.rsquared, ols.rsquared_adj)     # 0.521  0.442
print(ols.fvalue, ols.f_pvalue)           # 6.54   0.012
print(ols.pvalues)                        # const 0.020, price 0.040, advertising 0.014
```

How to read them:

| Number | Value | Meaning |
|---|---|---|
| R² | 0.521 | The model explains about 52% of the week-to-week variation in sales. |
| Adjusted R² | 0.442 | R² penalised for using 2 predictors on only 15 rows. |
| F-statistic, p | 6.54, 0.012 | Tests "all slopes are zero". p < 0.05, so the two predictors together beat the mean-only model. |
| Slope p-values | 0.040, 0.014 | Each predictor still helps when the other one is already in the model. |

The F-test compares the full model against the simplest one, which predicts the mean every week. A small p-value says the predictors
explain more than chance would. It does not say the model predicts well: 48% of the variation is still unexplained.

## Two cautions from the notebook

1. **Training-set evaluation.** The notebook predicts the same 15 weeks it trained on. With 15 rows that is all there is, but the R²
   is then an optimistic, in-sample number. Week 9 showed how cross-validation gives an honest estimate.
2. **R² range.** The notebook says R² lies between 0 and 1. That is true for a model with an intercept, scored on its own training
   data. On new data R² can be negative, as week 8 showed.

## What comes next

`LinearRegression` hides how it finds 306.53, −24.98 and 74.13. The rest of this week opens the box. Lessons 2-4 solve for them in
one step with matrices (the normal equation). Lessons 5-6 find them step by step with gradient descent, and show why the notebook's
version of that gets very different numbers.
