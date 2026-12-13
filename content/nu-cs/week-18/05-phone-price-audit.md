---
id: w18-05-phone-price-audit
title: "Auditing the smartphone price notebook: colours, leaks and a fair comparison"
week: 18
order: 5
minutes: 45
objectives:
  - find the substring bug in the notebook's colour extractor and fix it with whole-word matching
  - "list the leaks in the notebook's pipeline: scaling before the split and choosing k on the test set"
  - explain why a min-max-scaled target makes the reported MSE hard to read
  - rebuild the pipeline with a ColumnTransformer and compare against a baseline
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/mobilephone_price_prediction.ipynb (smartphone price prediction: missing data, feature engineering, one-hot encoding, feature scaling, linear regression, KNN)"}
verified: false
---
# Auditing the smartphone price notebook: colours, leaks and a fair comparison

The notebook predicts a phone's `best_price` from its brand, operating system, popularity, number of sellers, screen, memory, battery
and age. It uses every technique from lessons 1–4. It also shows, on real data, how each one goes wrong. All numbers below come from the
course's `phones_data.csv` (1 224 phones, release years 2013–2021).

## Step by step

```
load 1 224 phones → dropna (780 left) → phone_age, color from model_name → drop text columns
→ one-hot brand, os, color (77 columns) → MinMaxScaler on ALL rows, target included
→ split 80/20 → LinearRegression; KNN with k chosen on the test set
```

## Bug 1: "Red" inside "Redmi"

The colour extractor checks a list of colour names in order and returns the first one that appears *anywhere* in the model name:

```python
for color in color_list:
    if color.lower() in model_name.lower():
        return color
```

"Red" is first in the list, and Xiaomi's Redmi phones contain "red" in their name. Of the **94** phones labelled Red, **74** are
Redmis. A Redmi in black, blue or green is still labelled Red. The colour column ends up encoding "is a Redmi" more than colour.

The fix is to match whole words:

```python
words = re.findall(r"[a-z]+", model_name.lower())
for color in color_list:
    if color.lower() in words:
        return color
```

With whole words, **21** phones are red. The same trap catches any short name inside a longer word. Here "Bluish Black" happens to come
out as Black, because "blue" is not a substring of "bluish". That is luck, not design.

## Bug 2: rows lost to dropna

Lesson 1 already counted this: `dropna()` on the whole table keeps 780 phones. 236 of the lost phones were missing only
`lowest_price` and `highest_price`, which the notebook drops anyway. Dropping only where used columns are missing keeps 1 016 phones.

## Bug 3: scaling before the split

The notebook fits `MinMaxScaler` on all 780 phones and only then splits off the test set. The test phones' minimum and maximum shape the
scaling of the training phones: a small leak. For linear regression it changes nothing, because a linear model can undo any per-column
rescaling. For KNN, it changes the distances. Either way, the habit matters: fit on training rows only (lesson 3).

## Bug 4: a scaled target

The scaler also rescales `best_price`, the target. The notebook then reports a test MSE of **0.00883**. In what unit? It is the squared
error in "fractions of the price range of the 780 phones", which nobody can interpret. R² is unchanged by a linear rescaling of the
target (0.661 on the notebook's own split), but an error in price units is what a user needs. Keep the target in its own units, or
scale it with `TransformedTargetRegressor`, which converts predictions back.

## Bug 5: k chosen on the test set

The notebook tries k = 1 to 20 for `KNeighborsRegressor`, measures each on the test set, and picks the lowest test MSE (k = 5 on its
split). Then it reports that same test MSE. That is the mistake from week 16: the test set chose the model, so its score is no longer an
honest estimate. Choose k with cross-validation on the training rows (week 17).

## A fair rebuild

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GridSearchCV, KFold

cat = ["brand_name", "os", "color"]
num = ["popularity", "sellers_amount", "screen_size", "memory_size", "battery_size", "phone_age"]
pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), cat),
                         ("num", MinMaxScaler(), num)])
knn = GridSearchCV(make_pipeline(pre, KNeighborsRegressor()),
                   {"kneighborsregressor__n_neighbors": range(1, 21)},
                   cv=KFold(5, shuffle=True, random_state=0), scoring="neg_mean_squared_error")
```

With dropna only on used columns (1 016 phones), whole-word colours, a fixed reference year, the price in its own units and an 80/20 split
(`random_state=42`):

| model | test R² | test RMSE (price units) |
|:--|--:|--:|
| predict the training mean | — | 8 841 |
| KNN, k = 6 chosen by CV | 0.565 | 5 833 |
| linear regression | **0.715** | 4 720 |

Prices run from 214 to 56 082 (median 4 728), so an RMSE of 4 720 is still large: these features explain about 70% of the variance
and leave a lot unexplained. These numbers are not comparable with the notebook's, because the rows and the split differ. They are
honest, though: nothing in them was tuned on the test phones.

Prices are skewed, so week 9's log transform is a natural next step. On this split it did not help: fitting on log price gave test R²
0.643. Try it, but measure it.

## Common mistakes in this notebook, in one list

1. Substring matching for categories ("Red" in "Redmi").
2. `dropna()` before dropping unused columns.
3. Fitting the scaler before the split.
4. Scaling the target and reporting errors in scaled units.
5. Choosing a hyperparameter on the test set and reporting that test score.
