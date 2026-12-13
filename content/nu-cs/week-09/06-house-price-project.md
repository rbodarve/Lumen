---
id: w09-06-house-price-project
title: "An end-to-end house-price regression, done carefully"
week: 9
order: 6
minutes: 45
objectives:
  - "run a full regression workflow: split, explore, prepare, compare models by cross-validation, test once, interpret"
  - compare LinearRegression, Ridge and Lasso inside one leak-free pipeline
  - report test error in the original units with a baseline, and interpret coefficients honestly
  - list the checks that catch the common mistakes of this week
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house_price_prediction_using_MLR.ipynb (steps 1-5 and the coefficient of determination)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/house_prices_example/house-prices-regression-analysis-eda.ipynb (Lasso, Ridge and LinearRegression; mean squared error, mean absolute error and R²)"}
verified: false
---
# An end-to-end house-price regression, done carefully

This lesson puts the week together in one workflow for the house-price problem. The course notebook follows the same five steps
(understand, visualise, pre-process, select features, build). The version here adds the safeguards from weeks 6-9.

## The workflow

```
 1 split off a test set FIRST ─► 2 explore the training set ─► 3 build a preprocessing pipeline
        ─► 4 compare candidate models by cross-validation ─► 5 fit the chosen one, test ONCE ─► 6 interpret and report
```

Splitting first matters. Every decision afterwards (outlier bounds, which features to keep, which model wins) is made without peeking at
the test set, so the final test score stays an honest estimate.

## Steps 1-3 in code

```python
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression, Ridge, Lasso

train, test = train_test_split(df, test_size=0.2, random_state=0)          # 1
train.describe(); train.price.plot.hist()                                     # 2: skewed → model log(price)

numeric = ["area", "bedrooms", "bathrooms", "stories", "parking"]
categorical = ["mainroad", "guestroom", "basement", "airconditioning", "prefarea", "furnishingstatus"]
prep = ColumnTransformer([("num", StandardScaler(), numeric),
                          ("cat", OneHotEncoder(drop="first"), categorical)])  # 3
```

## Step 4: compare candidates, on the training set only

```python
candidates = {"ols": LinearRegression(), "ridge": Ridge(alpha=1.0), "lasso": Lasso(alpha=0.001)}
X_tr, y_tr = train.drop(columns="price"), np.log1p(train.price)
for name, est in candidates.items():
    s = cross_val_score(make_pipeline(prep, est), X_tr, y_tr, cv=5, scoring="neg_root_mean_squared_error")
    print(name, round(-s.mean(), 4), "±", round(s.std(), 4))
```

The scores are RMSEs on the **log** scale here, which is fine for *comparing* models with each other. If the candidates are within each
other's spread, prefer the simplest (plain OLS) or the most stable (ridge). The alpha values themselves should be tuned the same way, for
example with `RidgeCV` or `GridSearchCV`. These come with cross-validation in the additional topics.

## Step 5: one test evaluation, in pesos

```python
final = make_pipeline(prep, Ridge(alpha=1.0)).fit(X_tr, y_tr)
X_te = test.drop(columns="price")
pred = np.expm1(final.predict(X_te))                         # back to pesos
rmse = np.sqrt(np.mean((test.price - pred) ** 2))
base = np.sqrt(np.mean((test.price - train.price.median()) ** 2))   # predict the training median
r2 = 1 - np.sum((test.price - pred) ** 2) / np.sum((test.price - test.price.mean()) ** 2)
```

Report RMSE (or MAE) in pesos, next to the baseline and the test R². On a simulated version of the house data (545 houses; the generator is in
exercise 1), the three candidates score the same within noise (CV RMSE 0.183 ± 0.010 on the log scale), and the final ridge model gives:
"typical error about ₱0.74 M on houses that average ₱4.37 M; baseline error ₱1.12 M; test R² 0.55". That tells a reader far more than
"R² = 0.55" alone. (A median baseline is a sensible choice for skewed prices; the mean
also works.)

## Step 6: interpret honestly

```python
names = final[0].get_feature_names_out()
coefs = pd.Series(final[-1].coef_, index=names).sort_values()
```

With standardised numeric features and a log target, the simulated data gives a coefficient of 0.094 on `num__area`: one standard deviation
more area goes with about 10% higher price, holding the other features fixed. The dummy `cat__airconditioning_yes` = 0.137 means about 15%
higher price ($e^{0.137} ≈ 1.15$) than comparable houses without air conditioning. These are **associations** in this data. They describe the market, not what
would happen if an owner installed air conditioning.

## A checklist for this week's mistakes

1. Test set split off before any exploration or preprocessing?
2. All preprocessing (scaling, encoding, outlier bounds) fitted on training data only, ideally inside a pipeline?
3. Original text columns dropped, and one dummy level dropped per categorical feature?
4. `sm.add_constant` used with statsmodels?
5. Models compared by cross-validation or adjusted R², not by training R²?
6. Skewed target transformed, and predictions converted back before computing errors in the original units?
7. Test error reported next to a baseline?
8. Coefficients interpreted with "holding others fixed", multicollinearity checked (VIF), and no causal claims?

## Summary

- Split first; explore, prepare and choose models on the training set; test once.
- Put preprocessing and model in one pipeline; compare candidates with cross-validation.
- Report test RMSE/MAE in original units next to a baseline and R².
- Interpret standardised, log-target coefficients as approximate percentage effects, holding other features fixed, without causal claims.
