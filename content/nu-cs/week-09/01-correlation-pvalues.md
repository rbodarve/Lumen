---
id: w09-01-correlation-pvalues
title: "Correlation and p-values for choosing predictors"
week: 9
order: 1
minutes: 40
objectives:
  - compute and interpret the Pearson correlation coefficient r
  - explain what the p-value from scipy.stats.pearsonr tests, and what it does not
  - check predictor-target and predictor-predictor correlations, as the delivery-time notebook does
  - "recognise the limits of r: non-linear relations, outliers, and correlation without causation"
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/delivery_time_example/deliverytime.ipynb (correlation: scatterplots, pairplot, correlation coefficient and p-value for each pair, findings, correlation summary, heat map)"}
verified: false
---
# Correlation and p-values for choosing predictors

The delivery-time notebook asks: a courier's **travel time** depends on what? Candidates are miles travelled, number of deliveries and the
gas price. Before building any model, it measures how each candidate relates to the target, and to the other candidates. This lesson
explains the two numbers it prints for each pair: the correlation and the p-value.

## Pearson correlation r

$$r = \frac{\sum (x_i - \bar x)(y_i - \bar y)}{\sqrt{\sum (x_i - \bar x)^2}\,\sqrt{\sum (y_i - \bar y)^2}}$$

- $r$ lies between −1 and +1.
- +1: the points lie exactly on a rising line; −1: exactly on a falling line; 0: no *linear* relation.
- It has no units, and rescaling x or y (km instead of miles) does not change it.
- Rough reading: $|r| > 0.7$ strong, 0.3-0.7 moderate, < 0.3 weak. These cut-offs are conventions, not laws.

In simple regression, $r^2 = R^2$ (lesson w08-03), and the slope has the same sign as $r$.

```python
df.corr(numeric_only=True)                 # all pairs at once
import seaborn as sns
sns.heatmap(df.corr(numeric_only=True), annot=True, vmin=-1, vmax=1, center=0)
```

## The p-value from pearsonr

```python
from scipy.stats import pearsonr
res = pearsonr(df["miles"], df["travel_time"])
res.statistic, res.pvalue                  # r and the p-value
```

The p-value answers one narrow question: **if there were truly no linear relation in the population (true r = 0), how likely would a sample
correlation at least this far from 0 be?** A small p-value (by convention below 0.05) means the observed correlation is unlikely to be
chance alone. We then call it *statistically significant*.

What the p-value does **not** say:

- It is **not** the probability that the relation is real.
- It does **not** measure strength. With 10 000 points, r = 0.03 can have p < 0.01: "significant", yet useless for prediction. With 10
  points, r = 0.6 can have p > 0.05. Always read r **and** p together, and keep the sample size in mind.
- Testing many pairs raises the chance of a fluke. At p < 0.05, about 1 in 20 pairs with no real relation still looks significant.

## Two kinds of check

The notebook checks pairs in two groups.

**1. Each predictor against the target.** A predictor with a strong, significant correlation with travel time is a good candidate. In
the course data, miles and number of deliveries correlate strongly with travel time, and gas price only weakly.

**2. Predictors against each other.** If miles and number of deliveries are themselves strongly correlated (more deliveries usually means
more miles), they carry overlapping information. Putting both in one model causes **multicollinearity** (lesson 5): the model may predict
well, but the individual coefficients become unstable and hard to interpret. Often one of the pair is enough.

## Limits of r

- **Only linear relations.** $y = x^2$ on x from −3 to 3 has r ≈ 0, yet y is completely determined by x. Always look at the scatter plot
  (or `sns.pairplot(df)`).
- **Outliers.** One extreme point can create or destroy a correlation.
- **Correlation is not causation.** Ice-cream sales and drowning deaths correlate because both rise in hot weather. For prediction this is
  acceptable. For decisions ("ban ice cream") it is not.

## Summary

- Pearson r ∈ [−1, 1] measures linear association; it has no units; r² = R² in simple regression.
- `pearsonr(x, y)` returns r and a p-value: the chance of a correlation at least this strong if the true r were 0.
- Small p means "unlikely to be chance", not "strong" or "important". Read r with p and n.
- Check predictor-target correlations to find candidates, and predictor-predictor correlations to spot overlap.
- Look at scatter plots: r misses non-linear relations and is sensitive to outliers.
