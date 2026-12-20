---
id: w28-01-univariate-filter-and-a-loud-scaler
title: "A univariate filter on noisy Iris, and the scaler that made the noise loud"
week: 28
order: 1
minutes: 45
objectives:
  - read a univariate score plotted as minus log10 of the p-value
  - explain how min-max scaling can turn tiny noise columns into full-size features
  - compare a fix by feature selection with a fix by a different preprocessing choice
  - keep the selector inside the pipeline so it learns only from training rows
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/2 - Feature Selection/implementation/Filter_Method_Example_using_Univariate_Feature_Selection.ipynb (Iris plus 20 uniform noise columns, SelectKBest with f_classif, MinMaxScaler and LinearSVC with and without selection, weight comparison plot)"}
verified: false
---
# A univariate filter on noisy Iris, and the scaler that made the noise loud

This notebook follows a well-known scikit-learn gallery example. It adds 20 columns of random noise to the 4 Iris features, then classifies with a linear SVM twice: on all 24 columns, and on the 4 columns with the best ANOVA F score. Selection lifts test accuracy from **0.789 to 0.868**, and the selector picks exactly the 4 real features. The lesson the notebook draws is "feature selection removes noise". There is a second lesson hidden in the setup.

## The univariate score

`SelectKBest(f_classif, k=4)` computes an ANOVA F test for each column on its own (lesson 03 of week 27). The notebook plots −log₁₀(p-value), scaled so that the best column scores 1. That transformation is a good habit: p-values of 10⁻⁵⁰ and 10⁻³ are both "tiny", but on the −log₁₀ scale they are 50 and 3, so the real features stand out clearly from the noise.

The selector sits **inside** the pipeline, `make_pipeline(SelectKBest(...), MinMaxScaler(), LinearSVC())`, and is fitted on the training split only. That is the correct pattern.

## Where the problem came from

The noise columns are drawn from a uniform distribution on [0, 0.1]. The Iris features are measured in centimetres and vary by several units. Their ranges run from 2.4 cm (sepal and petal width) to 5.9 cm (petal length). So in raw units the noise spans a range 24 to 59 times smaller than the signal, and a linear model would nearly ignore it.

Then `MinMaxScaler` maps every column to [0, 1]. A noise column that ran from 0 to 0.1 now runs from 0 to 1, exactly like petal length. The scaler has turned whispers into voices of the same size as the real features. With 20 such columns and only 112 training rows, the SVM fits some of them and loses accuracy.

Try the same model with **no scaler** and all 24 columns: test accuracy is **0.974**, higher than either result in the notebook. The noise was harmless until the preprocessing amplified it.

This does not mean "never scale". Scaling is right when the units are arbitrary, and wrong when small spread really means "this feature barely varies". Here, the small range of the noise was the most useful fact about it, and min-max scaling deleted that fact.

## What to take away

1. **Feature selection works.** With uninformative columns that look as large as real ones, removing them helps. Here F tests found the 4 real features without error.
2. **Preprocessing is a modelling choice.** Every transform changes what the model can see. Before you reach for selection, ask whether an earlier step created the problem.
3. **Compare honestly.** A fair experiment changes one thing at a time and keeps the same split. Three results, all on the same test rows, tell the full story:

| Pipeline | Test accuracy |
|---|---|
| MinMaxScaler + LinearSVC, 24 columns | 0.789 |
| SelectKBest(4) + MinMaxScaler + LinearSVC | 0.868 |
| LinearSVC, 24 raw columns | 0.974 |

With only 38 test rows, one row is 2.6 percentage points, so treat small gaps with care. The gap between 0.789 and 0.974 is 7 rows: large enough to take seriously.

```python
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

raw = make_pipeline(LinearSVC()).fit(X_train, y_train)
print(raw.score(X_test, y_test))
```
