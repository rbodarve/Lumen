---
id: w18-01-features-missing-values
title: "Features and missing values: what to fill, with what, and from which rows"
week: 18
order: 1
minutes: 40
objectives:
  - name the main feature types and separate feature selection from feature engineering
  - fill gaps by mean, median, mode or interpolation and say when each fits
  - compute fill values from the training rows only and apply them to new rows
  - avoid losing rows to dropna on columns the model never uses
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/Feature_Engineering.ipynb (what are features, feature selection vs feature engineering, handling missing values)"}
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/mobilephone_price_prediction.ipynb (check for missing data, drop the missing data)"}
verified: false
---
# Features and missing values: what to fill, with what, and from which rows

## Features, selection and engineering

A feature is one measurable property of each example: a column of the table. The notebook names four main types:

| type | examples | usual treatment |
|:--|:--|:--|
| numerical | age, salary, screen size | scale for distance- and gradient-based models (lesson 3) |
| categorical | brand, colour, operating system | encode as numbers (lesson 2) |
| text | a review, a phone's model name | extract parts (lesson 4) or vectorise (week 13) |
| time series | daily prices | keep the order; split by time |

It then separates two activities:

- **Feature selection** keeps the useful columns and drops the rest. Fewer columns mean less noise and less variance (week 17).
- **Feature engineering** creates new columns or changes existing ones, such as a phone's age from its release date.

Both serve one goal: give the model the signal in a form it can use.

## Four ways to fill a gap

The notebook's toy table has one missing age and one missing salary:

| age | salary |
|--:|--:|
| 25 | 50 000 |
| 30 | 60 000 |
| — | 55 000 |
| 35 | — |
| 40 | 65 000 |

| method | missing age becomes | missing salary becomes | fits when |
|:--|--:|--:|:--|
| mean | 32.5 | 57 500 | symmetric numbers |
| median | 32.5 | 57 500 | skewed numbers or outliers (prices, incomes) |
| mode (most frequent) | any of the four (all tie) | any of the four | categories |
| interpolation | 32.5 (between 30 and 35) | 60 000 (between 55 000 and 65 000) | ordered rows, such as time series |

On this tiny table mean and median agree. On a skewed price column they do not. The 1 224 phone prices of lesson 5 have
mean 7 941 and median 4 728: a few luxury phones pull the mean up, but barely move the median. Interpolation only makes sense when neighbouring rows are related. In a shuffled table of phones, "the row above" is random.

The notebook uses scikit-learn's `SimpleImputer`:

```python
from sklearn.impute import SimpleImputer
df["age"] = SimpleImputer(strategy="mean").fit_transform(df[["age"]]).ravel()
```

## Fill values come from the training rows

A fill value is a statistic learned from data, just like a model weight. Compute it on the training rows, then apply the same value to
validation, test and future rows:

```python
imp = SimpleImputer(strategy="median").fit(X_train)   # learns medians from training rows only
X_train = imp.transform(X_train)
X_test = imp.transform(X_test)                         # the same medians
```

Computing the mean on all rows before splitting lets test rows influence training: a small leak. Putting the imputer inside a
`Pipeline` makes cross-validation refit it in every round (week 6). The Titanic exercise in lesson 6 shows the opposite mistake: it fills
the test file's gaps with the *test* file's own mean.

A gap can itself carry information. A phone with no listed battery size may be an obscure model. `SimpleImputer(add_indicator=True)`
adds a 0/1 column "was missing" next to the filled value, so the model can use that signal.

## Dropping rows: count what you lose

Dropping incomplete rows is the simplest fix, and sometimes the right one. But count first. The phone-price notebook calls
`df.dropna()` on the whole table of 1 224 phones and keeps **780**: it loses 36% of the data. The gaps are mostly in `lowest_price` and
`highest_price` (260 each), and the notebook later drops both columns because they are near-copies of the target. Dropping rows only
where a *used* column is missing keeps **1 016** phones:

```python
df = df.dropna(subset=used_columns)
```

236 phones were lost only because of columns the model never sees.

## Common mistakes

- Filling with statistics from all rows, or from the test set, instead of from the training rows.
- Using the mean on a skewed column with outliers.
- Interpolating a table whose row order means nothing.
- Calling `dropna()` before removing columns you were going to drop anyway.
