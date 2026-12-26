---
id: w12-04-titanic-missing-values
title: "Cleaning the Titanic data: missing values, imputation choices and three notebook bugs"
week: 12
order: 4
minutes: 45
objectives:
  - audit missing values per column and ask why they are missing
  - choose between dropping, a constant, the mean, median or mode, and group-wise imputation
  - avoid leakage by learning imputation values from training data only
  - find and fix three data-cleaning bugs in the course notebooks
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/titanic/logistic-regression-with-titanic-dataset.ipynb (dealing with missing values: Embarked, Cabin, Fare; concat train and test)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/titanic/titanic.ipynb (dropping columns, age bins, mode fill, embarked fill)"}
verified: false
---
# Cleaning the Titanic data: missing values, imputation choices and three notebook bugs

Real data has holes. The Titanic training file is a good place to practise, because each hole has a different cause. This lesson
audits the gaps, weighs the options for each, and then reviews what the course's two longer notebooks do, including three bugs.

## The audit

```python
df.isna().sum()[lambda s: s > 0]
# Age 177, Cabin 687, Embarked 2      (out of 891 rows)
```

Before choosing a fix, ask **why** each value is missing.

| Column | Missing | Likely reason | Consequence |
|---|---|---|---|
| Cabin | 687 (77%) | Cabin numbers were mostly recorded for first class | Missingness itself carries information |
| Age | 177 (20%) | Records were incomplete | Must impute or lose a fifth of the data |
| Embarked | 2 | Two isolated gaps | Any reasonable fill works |

Cabin is missing for 18.5% of first-class passengers, 91.3% of second class and 97.6% of third class. So "has a cabin number" is
almost a proxy for class. Filling Cabin with a made-up value hides that signal. The first notebook starts sensibly: it replaces
missing with the letter "N" and keeps only the deck letter. "Unknown" is then a category of its own. But a few lines later it replaces
every "N" with a deck guessed from the fare (`cabin_estimator`), which throws that signal away. Stop at the "N".

## The options

| Strategy | Good for | Risk |
|---|---|---|
| Drop rows | A handful of random gaps | Bias when gaps are not random; lost data |
| Drop the column | Mostly empty, low-value columns | Losing a signal (Cabin's missingness) |
| Constant / "missing" category | Categorical columns | None if the model can use the category |
| Mean | Symmetric numeric columns | Pulled by outliers |
| Median | Skewed numeric columns (Fare, Age) | Shrinks variance; spikes at one value |
| Mode | Categorical columns | Over-represents the common category |
| Group-wise (e.g. median age by title) | When another column predicts the gap | More code; must still use training data only |

For Age, the overall median is 28 and the mean 29.7. The median age by name title is far more informative: Master (a boy) 3.5,
Miss 21, Mr 30, Mrs 35. Filling a boy's missing age with 28 is clearly worse than 3.5.

Add a **missing-indicator** column (`age_missing = 1/0`) when the gap itself may predict the target. scikit-learn's
`SimpleImputer(add_indicator=True)` does it automatically.

## Leakage: learn the fill values from training data

The first notebook concatenates the Kaggle train and test files into `all_data` before filling Cabin, and fills the test file's one
missing Fare with a mean computed on test data. Statistics computed with test rows leak information about the test set into
training. On Kaggle that is a common, mild shortcut. In real projects it is a mistake: at prediction time you do not have the future
rows.

The fix is week 6's rule: fit every preprocessing step on the training split only. A `Pipeline` with `SimpleImputer` does this
for you inside cross-validation. Lesson 5 builds one.

## Three bugs in the notebooks

**1. The comment and the code disagree (first notebook).**

```python
## Replacing the null values in the Embarked column with the mode.
train.Embarked.fillna("C", inplace=True)
```

The mode of Embarked is "S" (644 of 889 known values), not "C". There is a defensible reason for "C": both passengers with a missing
port paid $80 in first class, which resembles Cherbourg's first-class fares. But then the comment should say that. A comment that
contradicts the code misleads the next reader.

**2. A filled copy that is never used (third notebook).**

```python
data_4 = data_2.fillna({'age': data_2['age'].mode()[0]})
data_3 = data_2.fillna({'embarked': 'S'})
data_5 = data_4.drop('class', axis=1)        # continues from data_4
```

`data_3` has Embarked filled, but the pipeline continues from `data_4`, which does not. The two missing ports are still missing
afterwards. Numbered copies (`data_2`, `data_3`, …) make this easy to miss. Chain the fills on one frame instead:

```python
clean = data_2.fillna({"age": data_2["age"].mode()[0], "embarked": "S"})
```

**3. `inplace=True` on a column (first notebook).** `train.Embarked.fillna("C", inplace=True)` works in older pandas but is
chained assignment. Under pandas' copy-on-write behaviour (the default from pandas 3.0) it changes nothing. pandas 2.3 still applies it, but
raises a FutureWarning. Write `train["Embarked"] = train["Embarked"].fillna("C")`.

## A note on the mode of a continuous column

The third notebook bins age into five groups and fills the gaps with the most common group. Binning first makes the mode meaningful.
On raw ages, the mode is 24: a single most-repeated value, not a summary of the distribution. For a continuous column, use the median.
