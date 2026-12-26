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
  - test whether near-copies of the same phone in train and test inflate the score
  - rebuild the pipeline with a ColumnTransformer and compare against a baseline
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/mobilephone_price_prediction.ipynb (smartphone price prediction: missing data, feature engineering, one-hot encoding, feature scaling, linear regression, KNN)"}
verified: false
---
# Auditing the smartphone price notebook: colours, leaks and a fair comparison

The notebook predicts a phone's `best_price` from its brand, operating system, popularity, number of sellers, screen, memory, battery
and age. It uses every technique from lessons 1–4. It also shows, on real data, how each one goes wrong. All numbers below come from the
course's `phones_data.csv` (1 224 phones, release years 2013–2021). The file is on the course's GitHub page; Lumen does not include it.

## Step by step

```
load 1 224 phones → dropna (780 left) → phone_age, color from model_name → drop text columns
→ one-hot brand, os, color (74 inputs + 3 price columns)
→ MinMaxScaler on ALL rows, target included, phone_age forgotten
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

With whole words, **21** phones are red, so 73 of the 94 labels were wrong. One of the 21 still is: "nubia Red Magic 5G 8/128GB Black" is a
black phone from a series called Red Magic. Colours usually come last in these names, so taking the *last* colour word would fix that
one too. The same trap catches any short name inside a longer word. Here "Bluish Black" happens to come
out as Black, because "blue" is not a substring of "bluish". That is luck, not design.

## Bug 2: rows lost to dropna

Lesson 1 already counted this: `dropna()` on the whole table keeps 780 phones. 236 of the lost phones were missing only
`lowest_price` and `highest_price`, which the notebook drops anyway. Dropping only where used columns are missing keeps 1 016 phones.

## Bug 3: scaling before the split

The notebook fits `MinMaxScaler` on all 780 phones and only then splits off the test set. The test phones' minimum and maximum shape the
scaling of the training phones: a small leak. For linear regression it changes nothing, because a linear model can undo any per-column
rescaling. For KNN, it changes the distances. Either way, the habit matters: fit on training rows only (lesson 3).

## Bug 4: a scaled target

The scaler also rescales `best_price`, the target. A clean rerun of the notebook gives linear regression a test MSE of **0.00883**. In what unit? It is the squared
error in "fractions of the price range of the 780 phones", which nobody can interpret. R² is unchanged by a linear rescaling of the
target (0.661 on the notebook's own split), but an error in price units is what a user needs. Keep the target in its own units, or
scale it with `TransformedTargetRegressor`, which converts predictions back.

## Bug 5: a feature the scaler forgot

The list of columns to scale leaves out `phone_age`. Every other input lies between 0 and 1, but the ages span several years. In a KNN
distance, one year of age now counts as much as the whole range of screen sizes. Linear regression does not care. KNN does: with age scaled
too, the best k on the notebook's split moves from 9 to 5.

## Bug 6: k chosen on the test set

The notebook tries k = 1 to 10 for `KNeighborsRegressor`, measures each on the test set, and picks the lowest test MSE (k = 9 in a
clean rerun). Then it reports that same test MSE. That is the mistake from week 16: the test set chose the model, so its score is no longer an
honest estimate. Choose k with cross-validation on the training rows (week 17).

## Read the saved output

The notebook's saved output shows a test R² of **−2 573 238 961 385 821 000 000** for linear regression, next to a training R² of 0.929. The notebook does not comment on it. A number like that is never a "bad
model"; it is a numerical accident. The likely cause is the one-hot step. `get_dummies` ran before the split, so three columns (two rare
brands and one operating system) are 1 only for test phones. In the training rows they are all zeros, and other dummy columns are copies of each other's
sums: the 74 inputs carry only 68 independent columns. The least-squares solution is then not unique, and rounding can produce enormous weights.
A clean rerun with scikit-learn 1.7 gives R² 0.661 instead. An encoder fitted on the training rows avoids the all-zero columns.
`Ridge` instead of plain least squares also handles the duplicated information, because its penalty keeps the weights small.

The saved numbers also come from cells run out of order: a table near the top already lists `phone_age`, which is created further
down. Use "Restart and run all" before you trust or share a notebook.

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
| predict the training mean | about 0 | 8 841 |
| KNN, k = 6 chosen by CV | 0.565 | 5 833 |
| linear regression | **0.715** | 4 720 |

These prices run from 840 to 55 338 (median 5 497), so an RMSE of 4 720 is still large: these features explain about 70% of the variance
and leave a lot unexplained. These numbers are not comparable with the notebook's, because the rows and the split differ. Nothing
in them was tuned on the test phones.

One split is still one split. Over 20 different splits, linear regression averages R² 0.717 (from 0.653 to 0.788) and KNN with k = 6
averages 0.662. Linear regression wins 16 of the 20.

Prices are skewed, so week 9's log transform is a natural next step. On this split it did not help: fitting on log price gave test R²
0.643, and in 5-fold cross-validation one fold even fell to −0.88. A small error on the log scale becomes a huge one for an expensive phone
after `exp`. Try it, but measure it.

## One more leak: the same phone twice

The table lists each colour and memory size of a phone as its own row. The 1 016 rows describe only about 605 different models, and 51% of the test
phones have the same model in the training rows, often at the same price. The test then partly asks "have you seen this phone?" instead of "what does a new phone cost?".
Keep all rows of a model in the same fold with `GroupKFold` (here the group is the brand plus the name before the memory size):

| 5-fold cross-validated R² | random folds | grouped by model |
|:--|--:|--:|
| linear regression | 0.715 | 0.685 |
| KNN, k = 6 | 0.661 | 0.611 |

Both scores fall, and KNN's falls more, because KNN is the model that looks up near-copies. If the goal is to price *new* models, the
grouped column is the honest one.

## Common mistakes in this notebook, in one list

1. Substring matching for categories ("Red" in "Redmi").
2. `dropna()` before dropping unused columns.
3. Fitting the scaler before the split.
4. Scaling the target and reporting errors in scaled units.
5. Scaling all inputs but one (`phone_age`).
6. Choosing a hyperparameter on the test set and reporting that test score.
7. Leaving an impossible R² in the saved output without a comment, and running cells out of order.
8. Splitting near-identical rows at random between train and test.
