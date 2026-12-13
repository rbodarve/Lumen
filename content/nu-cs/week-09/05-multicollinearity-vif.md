---
id: w09-05-multicollinearity-vif
title: "Multicollinearity: detecting it with correlations and VIF, and what to do"
week: 9
order: 5
minutes: 40
objectives:
  - explain what multicollinearity does to coefficients, standard errors and predictions
  - detect it with a correlation heat map and with the variance inflation factor (VIF)
  - compute VIF by regressing each predictor on the others
  - "choose a remedy: drop, combine, regularise, or accept it when only predictions matter"
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house_price_prediction_using_MLR.ipynb (step 4: feature selection, check for multicollinearity with .corr() and a heat map)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/delivery_time_example/deliverytime.ipynb (independent variable vs independent variable: this is multicollinearity)"}
verified: false
---
# Multicollinearity: detecting it with correlations and VIF, and what to do

Both of this week's case studies flag the same issue. In the delivery data, miles and number of deliveries move together. In the house data, the
notebook's step 4 checks the predictors' correlations before modelling. This lesson explains why that matters and gives a sharper tool than the
heat map.

## What goes wrong

When predictors are strongly related, the data contains little information about each one's **separate** effect. Least squares still finds a
best fit, but many different coefficient combinations fit almost equally well:

- coefficients become **unstable**: dropping a few rows can change them a lot, even flip their signs;
- **standard errors grow**, so p-values rise, and real effects can look insignificant (lesson 2);
- **predictions are mostly fine**, as long as new data has the same pattern of relations between predictors.

So multicollinearity is a problem for **interpreting** coefficients, much less for predicting.

## Detecting it: the correlation heat map

```python
sns.heatmap(X.corr(), annot=True, vmin=-1, vmax=1, center=0)
```

Pairs with |r| above about 0.8 are suspects. But a heat map shows only **pairs**. A predictor can be almost perfectly explained by a
*combination* of others (for example, `total_rooms ≈ bedrooms + bathrooms + other_rooms`), while no single pair looks alarming.

## The variance inflation factor

For predictor $j$, regress it on **all the other predictors** and take that regression's $R_j^2$:

$$\text{VIF}_j = \frac{1}{1 - R_j^2}$$

- VIF = 1: predictor $j$ is unrelated to the others.
- VIF = 5: $R_j^2 = 0.8$; VIF = 10: $R_j^2 = 0.9$. Common rules of thumb flag VIF above 5 or 10.
- Its square root is the factor by which the coefficient's standard error is inflated, compared with uncorrelated predictors. A VIF of 9 triples the standard error.

```python
from statsmodels.stats.outliers_influence import variance_inflation_factor
import statsmodels.api as sm
Xc = sm.add_constant(X)
{col: variance_inflation_factor(Xc.values, i) for i, col in enumerate(Xc.columns) if col != "const"}
```

Include the constant when computing VIFs. Without it, the auxiliary regressions are forced through the origin, and the values are wrong.

A simulated example: 200 houses with bedrooms, bathrooms, other rooms, and `total` ≈ their sum plus a little noise. The largest pairwise
correlation is only 0.71 (bedrooms with total), so the heat map looks tolerable. The VIFs tell the real story: bedrooms 24.9, bathrooms 8.8,
other rooms 14.0, total **50.8**. Computed without the constant, the same VIFs come out as 144, 61, 87 and 725: badly inflated.

## Remedies

| Situation | Remedy |
|---|---|
| two predictors measure nearly the same thing | **drop one** (keep the cheaper or more reliable one) |
| several predictors form a meaningful group | **combine** them (a sum, a ratio, an average, or a principal component) |
| you need all predictors and stable coefficients | **ridge regression** shrinks correlated coefficients towards each other (lesson w08-05) |
| you only need predictions | **accept it**, and check that new data keeps the same relations |
| dummy variables for every category plus an intercept | that is perfect collinearity, the dummy variable trap: **drop one level** (lesson w08-06) |

## Summary

- Multicollinearity makes coefficients unstable and standard errors large; predictions are usually unaffected.
- A correlation heat map finds correlated pairs; VIF also finds predictors explained by combinations of others.
- VIFⱼ = 1/(1 − Rⱼ²), from regressing predictor j on the others; flag values above 5–10. Compute with a constant.
- Remedies: drop, combine, ridge, or accept it when only predictions matter.
