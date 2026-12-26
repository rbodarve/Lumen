---
id: w09-04-preparing-features
title: "Preparing tabular features: yes/no columns, dummies and scaling"
week: 9
order: 4
minutes: 40
objectives:
  - convert yes/no columns to 0/1 and one-hot encode multi-category columns, then drop the originals
  - apply min-max and standard scaling fitted on training data only
  - explain why scaling does not change ordinary least-squares predictions but does matter for coefficients, regularisation and distance-based models
  - assemble the steps in a ColumnTransformer pipeline
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house_price_prediction_using_MLR.ipynb (step 3: pre-processing with get_dummies and drop)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house_prices.ipynb (feature engineering, feature scaling with MinMaxScaler fitted on the training set)"}
verified: false
---
# Preparing tabular features: yes/no columns, dummies and scaling

The house data mixes numbers (area, bedrooms), yes/no columns (main road, guest room, basement, hot-water heating, air conditioning,
preferred area) and one three-level column (furnishing status: furnished, semi-furnished, unfurnished). A linear model needs all of it as
numbers on sensible scales. The notebooks do this with `get_dummies`, `drop` and `MinMaxScaler`.

## Binary columns

A yes/no column needs one 0/1 column. Either map it directly, or one-hot encode with `drop_first=True`, which leaves exactly one column:

```python
binary = ["mainroad", "guestroom", "basement", "hotwaterheating", "airconditioning", "prefarea"]
df[binary] = df[binary].apply(lambda s: s.map({"yes": 1, "no": 0}))
```

Mapping makes the meaning explicit: 1 = yes. With `get_dummies(..., drop_first=True)`, the kept column's name tells you which value is 1
(for example, `mainroad_yes`).

## Multi-category columns

```python
status = pd.get_dummies(df["furnishingstatus"], drop_first=True, dtype=int)   # semi-furnished, unfurnished; furnished = reference
df = pd.concat([df.drop(columns="furnishingstatus"), status], axis=1)
```

This is the notebook's pattern: build the dummies, concatenate them, **drop the original text column**. Forgetting the drop leaves a text
column, and `fit` fails. Dropping one level avoids the dummy variable trap (lesson w08-06).

## Scaling

Two common scalers:

| Scaler | Transform | Result |
|---|---|---|
| `MinMaxScaler` | $(x - \min) / (\max - \min)$ | each column in [0, 1] |
| `StandardScaler` | $(x - \mu) / \sigma$ | each column with mean 0, standard deviation 1 |

The notebook fits the scaler on the training set and then transforms both sets, exactly the leak-free pattern of lesson w06-06:

```python
scaler = MinMaxScaler().fit(X_train)
X_train_s, X_test_s = scaler.transform(X_train), scaler.transform(X_test)
```

Test values can fall slightly outside [0, 1] after min-max scaling, because the min and max came from the training set. That is expected.

## When scaling matters, and when it does not

For **ordinary least squares**, scaling a column by a constant just rescales its coefficient by the inverse constant. The predictions and
R² stay **exactly the same**. So why scale?

- **Coefficient comparison.** After standardising, each coefficient is the effect of a one-standard-deviation change. Then you can compare
  "how much does area matter vs bedrooms" on a common footing. Raw coefficients depend on units (m² vs number of rooms).
- **Regularisation** (ridge, lasso) penalises coefficient size, so unscaled columns are penalised unequally (lesson w08-05).
- **Gradient descent** converges much faster on scaled features (lesson w07-06).
- **Distance-based models** such as KNN and k-means need it (weeks 6-7).

## Everything in one pipeline

`ColumnTransformer` applies different steps to different columns, and keeps every statistic fitted on training data only:

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression

numeric = ["area", "bedrooms", "bathrooms", "stories", "parking"]
categorical = binary + ["furnishingstatus"]
prep = ColumnTransformer([
    ("num", StandardScaler(), numeric),
    ("cat", OneHotEncoder(drop="first"), categorical),
])
model = make_pipeline(prep, LinearRegression()).fit(X_train, y_train)
```

Now the raw DataFrame goes in, and new houses are prepared exactly like the training data, with the same dummy columns.
A category that was not in the training data raises an error, unless you set `OneHotEncoder(handle_unknown="ignore")`.

## Summary

- Yes/no → one 0/1 column (map, or one-hot with drop_first). Multi-category → dummies with one level dropped; drop the original text column.
- MinMaxScaler → [0, 1]; StandardScaler → mean 0, std 1. Fit on training data, transform both sets.
- Scaling leaves OLS predictions unchanged but matters for comparing coefficients, regularisation, gradient descent and distance-based models.
- `ColumnTransformer` + `make_pipeline` bundles all preparation with the model and prevents leakage.
