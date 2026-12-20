---
id: w24-02-boosting-in-practice-rmsle
title: "Gradient boosting in practice: pipelines, XGBoost and training for RMSLE"
week: 24
order: 2
minutes: 45
objectives:
  - build a preprocessing pipeline whose statistics are learned from training data only
  - explain RMSLE and why training on log(1 + y) optimises it directly
  - choose XGBoost settings for trees, learning rate and early stopping
  - audit a boosting notebook for train/test skew, lost rows and arbitrary category codes
sources:
  - {id: nu-ccadmacl, scope: "Activities/2.ipynb (Exercise 2: insurance premium regression, date features, ColumnTransformer pipeline, XGBRegressor, validation RMSLE, submission file)"}
  - {id: nu-ccadmacl, scope: "Activities/Exercise2_.ipynb (hand-written imputers and category maps, xgb.train with DMatrix, clipping negative predictions)"}
  - {id: nu-ccadmacl, scope: "Activities/Exercise2.ipynb (the exercise template and its five steps)"}
verified: false
---
# Gradient boosting in practice: pipelines, XGBoost and training for RMSLE

Exercise 2 asks for gradient boosting on a Kaggle playground task: predict an insurance **Premium Amount** from about twenty columns (age, income, health score, policy type, a policy start date, and more). The template lists five steps: load, preprocess, pipeline, train, evaluate. The two finished notebooks show one clean approach and one with several traps.

## Step 1: learn every statistic from the training split

A preprocessing step "learns" something: an imputer learns a median, a scaler learns a mean and a standard deviation, an encoder learns the list of categories. That learning must use **training data only**. The validation set and the test set are then transformed with the same numbers.

The cleaner notebook does this with one `make_column_transformer`:

- numeric columns: `SimpleImputer(strategy="mean")`, then `StandardScaler()`
- text columns: `SimpleImputer(strategy="most_frequent")`, then `OneHotEncoder(handle_unknown="ignore")`

It calls `fit_transform` on the training split and only `transform` on the validation split and the test file. Put the model into the same `Pipeline` and even that bookkeeping disappears, because `pipeline.fit(X_train, y_train)` fits every step in order.

The other notebook builds its imputers by hand and calls `fit_transform` on the **test** file, then again on the training file. The test file's medians are different numbers, so the same raw value can become different model inputs in the two files. This is **train/test skew**: the model is evaluated on inputs prepared differently from the ones it learned from.

## Step 2: do not throw away what the pipeline could fix

The cleaner notebook still calls `dtr.dropna(inplace=True)` before the split. Every training row with a missing value in *any* column goes. With missing values spread over many columns, that can be a large part of the training set; check with `df.isna().any(axis=1).mean()`. The imputers then never see a missing value during training, but the test file still has them. Drop rows only when the target is missing. Let the imputers handle the features.

## Step 3: encode categories honestly

The hand-written notebook maps categories to integers: Urban 0, Rural 1, Suburban 3; Premium 0, Comprehensive 1, Basic 3. Those numbers invent an order and gaps that the data does not have. Trees cope better than linear models, because a tree can still isolate one code with two splits, but it costs splits and makes the model harder to read. Use one-hot encoding for nominal columns. Keep integer codes for truly ordered ones, such as Poor < Fair < Good < Excellent.

The date column shows a smaller trap. `Policy Start Date` was split into year, month, day, **hour, minute and second**. If the dates carry no time of day, the last three columns are constant and useless. Look at a feature before you add it.

## Step 4: train for the metric you are scored on

The competition scores **RMSLE**, root mean squared logarithmic error:

$$\text{RMSLE} = \sqrt{\frac{1}{n} \sum_{i=1}^{n} \left(\log(1 + \hat{y}_i) - \log(1 + y_i)\right)^2}$$

It measures *relative* error: predicting 110 for 100 costs about as much as predicting 1,100 for 1,000. Both notebooks train with plain squared error on the raw premium. Then large premiums dominate training, and some predictions come out negative, so one notebook has to clip them to 0 before the metric can even be computed.

The fix is one line on each side:

- train on `z = np.log1p(y)` with squared error;
- predict `np.expm1(model.predict(X))`.

Squared error on $\log(1 + y)$ is exactly the inside of the RMSLE, so the model now minimises the score you are judged on. The predictions are also never below −1, and in practice they are positive. In scikit-learn, `TransformedTargetRegressor(regressor=..., func=np.log1p, inverse_func=np.expm1)` packages the same idea.

## Step 5: XGBoost settings that matter

`XGBRegressor(n_estimators=1000, learning_rate=0.01, max_depth=7)` in the cleaner notebook follows lesson 01: many small steps. Four settings matter most:

| Setting | What it controls | Typical start |
|---|---|---|
| `learning_rate` | step size η per tree | 0.05–0.1 |
| `n_estimators` | number of trees | high, cut by early stopping |
| `max_depth` | interactions per tree | 3–8 |
| `subsample`, `colsample_bytree` | rows and columns per tree | 0.7–0.9 |

Rather than guessing `n_estimators`, pass a validation set and use **early stopping**: training stops when the validation score has not improved for a set number of rounds, such as 100. The hand-written notebook passes `evals=[(dtrain, "train"), (dtest, "validation")]` but no stopping rule, so it only prints the scores.

Its `"tree_method": "gpu_hist"` is the old spelling. Current XGBoost releases use `tree_method="hist"` with `device="cuda"` for a GPU, or no device setting for the CPU.

## A last check before you submit

The hand-written notebook takes the `id` column from the sample submission and the predictions from the test file. That works only if both files list the rows in the same order. Take the ids from the test file you predicted on, as the cleaner notebook does.
