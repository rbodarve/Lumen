---
id: w24-03-feature-selection
title: "Feature selection: filter, wrapper and embedded methods"
week: 24
order: 3
minutes: 45
objectives:
  - tell filter, wrapper and embedded selection methods apart and name one scikit-learn tool for each
  - explain why a variance threshold on unscaled columns measures units, not usefulness
  - keep feature selection inside the training data, so the test score stays honest
  - report a test score for the trained model, not for a model refitted on the test set
sources:
  - {id: nu-ccadmacl, scope: "Activities/Exercise1_2024-12-13.ipynb (California housing; all features, VarianceThreshold filter, RFE wrapper with a random forest, SelectFromModel embedded, RMSE/MSE comparison)"}
  - {id: nu-ccadmacl, scope: "Activities/Exercise1.ipynb (the exercise template: five tasks)"}
verified: false
---
# Feature selection: filter, wrapper and embedded methods

Exercise 1 uses the California housing data: 20,640 block groups, eight numeric features (median income, house age, average rooms and bedrooms, population, average occupancy, latitude, longitude) and the median house value in units of $100,000. The task: train a regression model on all features, then select features with one filter, one wrapper and one embedded method, and compare the four models by RMSE.

Fewer features can mean a simpler model, faster training, less overfitting and easier explanations. They can also mean a worse model, so selection must be judged by honest validation.

## Three families

| Family | How it chooses | Uses a model? | scikit-learn examples |
|---|---|---|---|
| **Filter** | a statistic per feature, computed once | no | `VarianceThreshold`, `SelectKBest(f_regression)`, `mutual_info_regression` |
| **Wrapper** | searches subsets, scoring each with a model | yes, many fits | `RFE`, `SequentialFeatureSelector` |
| **Embedded** | selection happens while the model trains | yes, one fit | `Lasso` (L1), tree importances with `SelectFromModel` |

Filters are cheap but judge each feature alone, so they miss features that help only in combination. Wrappers see combinations but cost many fits and can overfit the selection itself. Embedded methods sit between the two.

## The filter: what a variance threshold measures

The notebook runs `VarianceThreshold(threshold=0.5)` on the raw columns. Variance carries the square of the column's unit. Population has a standard deviation of about 1,100 people, house age about 12.6 years, average bedrooms about 0.47. So the threshold removes **AveBedrms** and keeps Population, only because of the units. Measure population in thousands and its variance falls by a factor of a million. A variance threshold is useful for one job: removing constant or almost-constant columns. Measure usefulness with a statistic that relates the feature to the target, such as correlation, the F statistic or mutual information.

The notebook also fits the selector on `df`, which still contains the target column. The target passed the threshold and was dropped afterwards, so no harm was done this time. A selector should never see the target as a feature.

## The wrapper and the embedded method: where they look

`RFE` (recursive feature elimination) fits a model, drops the weakest feature, and repeats until the requested number remains. The notebook asks for 6 of 8 features, ranked by a `RandomForestRegressor`. `SelectFromModel` fits one forest and keeps the features whose importance is above the mean importance.

Both run on **all 20,640 rows**, before the train/test split. The test rows therefore helped choose the features that the test set later scores. That is **selection leakage**: a mild form of looking at the answers. The fix is to make selection one step of the model:

```python
from sklearn.pipeline import make_pipeline
from sklearn.feature_selection import RFE
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_val_score

model = make_pipeline(RFE(LinearRegression(), n_features_to_select=6), LinearRegression())
scores = cross_val_score(model, X_train, y_train, scoring="neg_root_mean_squared_error", cv=5)
```

Now every cross-validation fold selects features from its own training part only.

The notebook has a quieter mismatch too. A random forest chose the features, but a linear regression uses them. Latitude and longitude matter to a forest through their interactions. A linear model may want a different set. Rank features with the model you will deploy, or accept that the ranking is a heuristic.

## Reporting the test score

After each model, the notebook prints `sm.OLS(yTest, xTestScaled).fit().rsquared`. That line fits a **new** least-squares model on the test set, with no intercept, because statsmodels adds a constant only when you call `sm.add_constant`. Without the intercept, statsmodels reports the *uncentered* R², which is usually far higher. The number says nothing about the model that was trained. The test score of the trained model is `r2_score(yTest, yTestPred)`, next to the RMSE that the notebook already computes.

A last small slip: the embedded cell prints `df3.columns` (the wrapper's choice) but trains on `df4`. Print what you use.

## Reading the comparison

When the four RMSE values differ by a few thousandths, the honest conclusion is "no difference", not a ranking. Compare cross-validated scores with their spread across folds, and decide whether the simpler model is worth a small loss.
