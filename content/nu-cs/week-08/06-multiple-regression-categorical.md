---
id: w08-06-multiple-regression-categorical
title: "Multiple linear regression with categorical features: the company profit example"
week: 8
order: 6
minutes: 45
objectives:
  - fit a regression with several predictors and interpret each coefficient "holding the others fixed"
  - use a correlation matrix to explore predictors before modelling
  - one-hot encode a categorical predictor and avoid the dummy variable trap
  - explain why training R² never falls when predictors are added, and use adjusted R² or test R²
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/company_profit_example/company_profit.ipynb (visualisation, correlation matrix, encoding categorical data, avoiding the dummy variable trap, fitting, coefficients, intercept, R squared)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/company_profit_example/company_profit2.ipynb (preprocessing, null check, encoding, training, score, comparing predicted results)"}
verified: false
---
# Multiple linear regression with categorical features: the company profit example

The company-profit notebooks predict a start-up's **profit** from its spending on R&D, administration and marketing, plus the
**state** where it operates. That is several numeric predictors and one categorical predictor: the typical shape of real tabular data.
Week 10 covers the matrix mathematics of multiple regression. This lesson covers how to use it and how to read it.

## The model

With $p$ predictors, the model is

$$\hat y = b + w_1 x_1 + w_2 x_2 + \dots + w_p x_p$$

`LinearRegression` fits it with exactly the same code as before. `coef_` now holds one weight per column.

**Interpretation**: $w_j$ is the predicted change in $y$ for a one-unit increase in $x_j$, **with all other predictors held fixed**. That
"holding fixed" matters. In simple regression, marketing spend might look strongly related to profit only because companies that market more
also spend more on R&D. The multiple-regression coefficient separates the two effects, as far as the data allows.

## Explore first: the correlation matrix

```python
df.corr(numeric_only=True)          # pairwise Pearson correlations
```

The notebook draws it as a heat map. Read two things:

- the column for **profit**: which predictors move with the target (R&D spend usually correlates most strongly);
- correlations **between predictors**: if two predictors are highly correlated (say R&D and marketing at 0.8), their individual
  coefficients become unstable. This is **multicollinearity**. Predictions can still be fine, but you should not read much into either
  coefficient alone.

## Encoding the state, and the dummy variable trap

`state` is nominal (lesson w06-01), so it is one-hot encoded: one 0/1 column per state. With three states, every row has exactly one 1
among the three columns, so the three columns always **sum to 1**, the same as the intercept's constant column. The columns are then
perfectly collinear: one of them is redundant. This is the **dummy variable trap**. Plain least squares then has no unique solution
(libraries still return *an* answer, but its coefficients cannot be interpreted).

The fix: **drop one category**, which becomes the reference.

```python
X = pd.get_dummies(df.drop(columns="profit"), columns=["state"], drop_first=True, dtype=int)
# or: OneHotEncoder(drop="first")
```

The remaining dummy coefficients are now read **relative to the dropped state**. For example, a coefficient of 2 000 on `state_Florida`
(with California dropped) means "Florida companies earn 2 000 more than comparable California companies, holding spend fixed".

## Fit, score, compare

```python
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
reg = LinearRegression().fit(X_train, y_train)
dict(zip(X.columns, reg.coef_)), reg.intercept_
r2_score(y_test, reg.predict(X_test))          # same as reg.score(X_test, y_test)
pd.DataFrame({"actual": y_test, "predicted": reg.predict(X_test)})   # the notebook's comparison table
```

## More predictors never lower training R²

Adding a column can only keep SSE the same or lower it: in the worst case, the model gives the new column weight 0. So training R² never
falls, **even if the new column is pure noise**. Two remedies:

- **Adjusted R²** penalises the number of predictors $p$:
  $\;R^2_{adj} = 1 - (1 - R^2)\dfrac{n - 1}{n - p - 1}$. It rises only if a new predictor improves the fit by more than a pure-noise column would on average.
- **Test R²** (or cross-validation) judges the model on data it did not train on, which handles the issue directly.

With 50 companies and 5 predictors, a training R² of 0.95 becomes an adjusted R² of about 0.944. With 15 predictors, the same R² would
drop to about 0.928.

## Summary

- Multiple regression: ŷ = b + Σ wⱼxⱼ. Each wⱼ is the effect of xⱼ with the other predictors held fixed.
- Explore with `df.corr()`; highly correlated predictors (multicollinearity) make individual coefficients unstable.
- One-hot encode nominal predictors and drop one category (`drop_first=True`) to avoid the dummy variable trap. Read dummy coefficients relative to the dropped category.
- Training R² never falls when predictors are added; use adjusted R² or test R².
