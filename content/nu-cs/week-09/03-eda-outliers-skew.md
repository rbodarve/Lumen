---
id: w09-03-eda-outliers-skew
title: "Exploratory data analysis for regression: distributions, outliers and skew"
week: 9
order: 3
minutes: 40
objectives:
  - read box plots and histograms of a target and its predictors
  - detect outliers with the 1.5 × IQR rule, and decide whether to remove, keep or cap them
  - recognise right-skewed targets and apply a log transform, converting predictions back correctly
  - explore a categorical predictor's effect with grouped box plots
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house-prices-regression-analysis-eda.ipynb (data information, bar plot, box plots, dealing with outliers in price and area, grouped box plot, distplot, heat map, scatter and pair plots)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house_prices.ipynb (the same EDA steps)"}
verified: false
---
# Exploratory data analysis for regression: distributions, outliers and skew

The house-price notebooks predict a house's **price** from its area, bedrooms, bathrooms, stories, parking and several yes/no amenities.
Before modelling, they spend many cells on plots. This lesson explains what those plots are for and what to do about the problems they reveal.

## Look at each variable's distribution

```python
df.info(); df.describe()
fig, axs = plt.subplots(2, 3, figsize=(12, 6))
for ax, col in zip(axs.flat, ["price", "area", "bedrooms", "bathrooms", "stories", "parking"]):
    ax.boxplot(df[col]); ax.set_title(col)
```

A **box plot** shows the median (the line), the middle 50% of values (the box, from Q1 to Q3) and "whiskers" up to 1.5 box-lengths beyond the
box. Points past the whiskers are drawn individually: candidate **outliers**.

```
        ·  ·          ← outliers (beyond Q3 + 1.5·IQR)
        │
     ┌──┴──┐  Q3
     │─────│  median
     └──┬──┘  Q1
        │
```

A histogram (the notebook's `distplot`, now `sns.histplot(..., kde=True)`) shows the shape. House prices, incomes and city sizes are typically
**right-skewed**: most values are moderate, and a long tail stretches to the right.

## The 1.5 × IQR rule

The interquartile range is IQR = Q3 − Q1. The notebook keeps only rows inside $[Q1 - 1.5\,\text{IQR},\; Q3 + 1.5\,\text{IQR}]$:

```python
q1, q3 = df.price.quantile([0.25, 0.75])
iqr = q3 - q1
df = df[(df.price >= q1 - 1.5 * iqr) & (df.price <= q3 + 1.5 * iqr)]
```

It applies the rule to price, then to area. The rule is a convention, not a law. Before deleting, ask *why* a value is extreme:

| Cause | Action |
|---|---|
| a data-entry error (an area of 1 m², a price with an extra zero) | fix it or remove the row |
| a genuine but rare case (a mansion) | keep it if the model must handle such cases; otherwise remove it and **state** that the model covers only the normal range |
| a heavy-tailed variable | transform it (below) instead of deleting the tail |

Two cautions. Removing rows changes what the model has seen, so it will be unreliable for houses like the removed ones. If you filter
the test set too, the test score describes only houses inside the bounds, so say that in the report. And filter with
statistics from the **training** data only. Computing quartiles on the full dataset before splitting is a mild form of leakage (lesson
w06-06).

## Log-transform a skewed target

Least squares works best when errors are roughly symmetric with similar spread everywhere. A right-skewed price breaks both. Expensive
houses have large errors that dominate the SSE, and residual plots show a funnel (lesson w08-02). The standard fix is to model the
**logarithm**:

```python
y_log = np.log1p(df.price)            # log(1 + price); safe if a value is 0
model.fit(X_train, np.log1p(y_train))
price_pred = np.expm1(model.predict(X_test))      # back to pesos
```

- On the log scale the distribution is far more symmetric, and errors become **relative**. A coefficient now means "a one-unit change in x
  multiplies the price by about $e^{w}$". For small w, that is about a $100w$ % change.
- **Always convert predictions back** before reporting RMSE in pesos. An RMSE computed on log-prices is not comparable with one computed on prices.
- The converted prediction estimates the **median** price for such houses, not the mean. For a right-skewed price the mean is higher, so
  a sum of many predictions comes out too low.

## Categorical predictors: grouped box plots

```python
sns.boxplot(x="furnishingstatus", y="price", hue="airconditioning", data=df)
```

One box per category (and per hue) shows whether the category shifts the price. Overlapping boxes suggest a weak effect. Clearly separated boxes suggest a feature worth encoding (next lesson).

## Summary

- Box plots show median, quartiles and outliers; histograms show shape. Prices are usually right-skewed.
- The 1.5 × IQR rule flags outliers; decide by cause (error, rare case, heavy tail), compute the bounds on training data, and document removals.
- Model `log1p(price)` for skewed targets; convert predictions back with `expm1` before computing errors in the original units.
- Grouped box plots show whether a categorical predictor shifts the target.
