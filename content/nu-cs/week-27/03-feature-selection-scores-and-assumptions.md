---
id: w27-03-feature-selection-scores-and-assumptions
title: "Feature selection in scikit-learn: what each score assumes"
week: 27
order: 3
minutes: 50
objectives:
  - match each filter score (variance, chi-square, ANOVA F, mutual information, Pearson correlation) to the data it is valid for
  - show that the chi-square score depends on the units of a continuous feature
  - explain why Pearson correlation with a class code depends on how the classes are numbered
  - compare the sets that different methods select, and keep selection inside cross-validation
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/2 - Feature Selection/implementation/Different_Feature_Selection_using_sci_kit_learn.ipynb (wine data: VarianceThreshold, mutual_info_classif, f_classif, SelectKBest with chi2, Pearson correlation filter, RFE and SelectFromModel with a random forest)"}
  - {id: nu-ccadmacl, scope: "Course Materials/2 - Feature Selection/Feature Selection in Machine Learning_2025-03-20.pdf (need for feature selection, filter and wrapper methods with examples)"}
verified: false
---
# Feature selection in scikit-learn: what each score assumes

Week 24 introduced the three families: filter, wrapper and embedded. The slides for this week repeat them. The implementation notebook is new: it runs seven selectors on scikit-learn's wine data (178 wines, 13 chemical measurements, 3 cultivars) and keeps 5 features with each. Every selector runs without an error. Two of them still give answers that mean little, because their scores assume a different kind of data.

## What each filter score measures

| Score | Valid for | Measures |
|---|---|---|
| `VarianceThreshold` | any feature | spread of the feature alone, in its own units; ignores the target |
| `chi2` | non-negative **counts** or frequencies, class target | how far class totals of the feature are from what independence predicts |
| `f_classif` | continuous feature, class target | ANOVA F: between-class over within-class variance of the feature |
| `mutual_info_classif` | any feature, class target | any dependence, also non-linear; estimated, so it has noise |
| Pearson correlation | continuous feature, continuous (or binary) target | linear association |

Week 24 showed that the variance threshold depends on units. On wine, `VarianceThreshold(0.2)` keeps 10 of the 13 features, and the reason is units, not usefulness.

## chi2 on measurements: the units decide

`chi2` treats each feature value as a count. It adds up the feature's values per class and compares those totals with what equal rates would give. That is valid for word counts. For a measurement it means the score grows with the size of the numbers. Multiply `proline` by 10 (a change of unit) and its chi-square score becomes exactly 10 times larger.

So on wine, `SelectKBest(chi2, k=5)` picks `proline`, `magnesium`, `alcalinity_of_ash`, `color_intensity` and `flavanoids`. Proline runs from about 280 to 1680, and magnesium is near 100. ANOVA F, mutual information and RFE agree with each other on a different set: alcohol, colour intensity, flavanoids, `od280/od315_of_diluted_wines` and proline. Magnesium and alcalinity are there only because of their units.

Use `chi2` for count data. For measurements, use `f_classif` or `mutual_info_classif`.

## Pearson correlation with a class code

The notebook adds the class label (0, 1, 2) as a column, computes the correlation of every feature with it, and keeps the strongest. But the numbers 0, 1, 2 are names, not amounts. If you swap the names of classes 0 and 1, nothing about the wines changes. Yet the five most correlated features change from flavanoids, hue, od280, proline and total phenols to alcohol, colour intensity, hue, malic acid and od280. Only two features stay.

Pearson correlation with the target is fine for a regression target or a binary one. For three or more classes, use `f_classif`: it asks whether the class **means** differ, whatever the classes are called.

The same cell also drops one of each pair of features with correlation above 0.65. Which one goes depends on the column order. And a leftover line removes a column called `quality`, which belongs to a different wine data set: it does nothing here.

## Do the methods agree?

On these data, `f_classif`, `mutual_info_classif` and RFE with a random forest pick the same five features. `SelectFromModel` keeps 6 (it uses a threshold, the mean importance, not a count), and they include those five. Agreement like this is a good sign: the signal is strong and the choice is stable.

It is not always so. With many weak or correlated features, different methods, or the same method on a new sample, pick different sets. Two habits help:

1. **Compare the selected sets.** The share of features two sets have in common (the Jaccard index: size of the intersection divided by size of the union) is a quick stability check.
2. **Select inside cross-validation.** Every selector in the notebook looks at all 178 wines, labels included. Any test score computed afterwards is too optimistic, as week 24 showed. Put the selector in a pipeline, so each fold selects from its own training part:

```python
from sklearn.pipeline import make_pipeline
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score

pipe = make_pipeline(StandardScaler(), SelectKBest(f_classif, k=5), LogisticRegression(max_iter=1000))
print(cross_val_score(pipe, X, y, cv=5).mean())
```

## The slides' wrapper example

The slides describe the wrapper method with a "book" data set: train on one subset of columns, then another, and keep the subset with the best output. That is correct, with one condition. "Best output" must be measured on held-out data (a validation split or cross-validation). If it is measured on the training data, the wrapper simply keeps the subset that overfits most. `RFECV` in scikit-learn does the cross-validated version for you.
