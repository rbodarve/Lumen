---
id: w18-04-creating-features
title: "Creating features: polynomials, interactions, text extraction and dates"
week: 18
order: 4
minutes: 40
objectives:
  - add polynomial and interaction terms and show when an interaction helps a linear model
  - recognise when created features only duplicate existing ones
  - extract numbers from text with a regular expression and check the result against known values
  - build date features that stay the same every time the notebook runs
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/Feature_Engineering.ipynb (feature creation: polynomial features, interaction terms, domain-specific features, memory and phone_age)"}
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/mobilephone_price_prediction.ipynb (feature engineering: phone_age)"}
verified: false
---
# Creating features: polynomials, interactions, text extraction and dates

A linear model can only add up its inputs, each times a weight. Feature creation gives it new inputs, so that a weighted sum can express
curves, combinations and facts hidden in text. The notebook names three kinds: polynomial features, interaction terms and
domain-specific features.

## Interactions: when the effect of one feature depends on another

Suppose the target is the product of two features, y = x1 · x2, plus noise. A linear model on x1 and x2 can only fit a tilted plane.
Add the product as a third column and the model can fit the surface exactly. On 300 such points, 5-fold cross-validated R²:

| inputs | R² |
|:--|--:|
| x1, x2 | 0.844 |
| x1, x2, x1·x2 | **0.993** |

Real examples: the price of a house depends on area *times* price per square metre in its district; a drug's effect may depend on dose
*and* age together. `PolynomialFeatures(2)` creates all squares and products at once. For two inputs it returns six columns:
`1, x1, x2, x1², x1·x2, x2²`. The count grows quickly: degree 2 on 30 features gives 496 columns, and week 8 showed how high degrees
overfit.

## When new features add nothing

The notebook's toy example creates `x1_squared` and `x1_x2_interaction` from:

| x1 | x2 |
|--:|--:|
| 1 | 10 |
| 2 | 20 |
| 3 | 30 |
| 4 | 40 |
| 5 | 50 |

Here x2 is exactly 10 · x1, so the correlation between x1 and x2 is 1.000. Then x1 · x2 = 10 · x1², and the "interaction" column is
exactly ten times the squared column. Four columns hold only two pieces of information. For a linear model that is perfect
multicollinearity (week 9): the coefficients are not unique. Before you create features, check that the inputs are not already copies
of each other.

## Extracting numbers from text

The notebook pulls memory out of a phone's model name:

```python
df["memory"] = df["model_name"].str.extract(r"(\d+)(?=GB)").astype(float)
```

The pattern reads: one or more digits, followed by "GB" (the lookahead `(?=GB)` checks for "GB" without capturing it). On the toy
name "Iphone Pro Max 16GB Titanium" it returns 16. The notebook calls this number the phone's RAM.

The real phone data writes memory as RAM/storage, as in "Galaxy A52 4/128GB Black". There the pattern returns **128**: the storage,
not the RAM, because only the digits right before "GB" match. Always check an extractor against a column you already trust. In the
phone table, the extracted value equals the existing `memory_size` column in 904 of the 908 names where it finds a match, so
`memory_size` is storage. The other four are worth a look. Two are "4/128GB" phones that the table lists as 64, one is a 64 that the table
lists as 128, and one is "6GB/256GB", where the pattern stops at the first match and returns the RAM. To get both parts:

```python
df[["ram", "storage"]] = df["model_name"].str.extract(r"(\d+)/(\d+)GB").astype(float)
```

717 names follow the RAM/storage pattern. Names without it get NaN, which lesson 1 handles.

## Dates

The notebook builds a phone's age:

```python
current_year = datetime.now().year
df["phone_age"] = current_year - release_year
```

This makes the feature change every New Year: run the same notebook in 2024 and in 2026 and every phone_age differs by two. The model
itself barely notices (a shift is absorbed by the intercept, or removed by min-max scaling), but saved results, plots and any rule such
as "age > 5" silently change. Use a fixed reference date, such as the date the data was collected, and write it down. The phone file does not state
its collection date, so the latest release year is a sensible stand-in:

```python
REFERENCE_YEAR = 2021   # latest release year in the data
```

Other useful date features: month or day of week (for seasonal effects), and the time since an event. The release years in the phone
data run from 2013 to 2021.

## Common mistakes

- Creating features from columns that are already copies of each other.
- Trusting a regular expression without checking what it captured.
- Using `datetime.now()` in a feature, so results change with the calendar.
- Adding high-degree polynomial features without regularisation or validation.
