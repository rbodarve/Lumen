---
id: w18-03-feature-scaling
title: "Feature scaling: min-max, z-score and robust scaling, and which models care"
week: 18
order: 3
minutes: 40
objectives:
  - explain why features on very different ranges distort distance- and gradient-based models
  - compute min-max, z-score and robust scaling by hand from training statistics
  - compare how each scaler treats an outlier
  - say which models need scaling and which do not
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Scaling.pdf (what is feature scaling, why feature scaling, min-max normalization, z-score normalization)"}
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/Feature_Engineering.ipynb (scaling and normalizing data)"}
verified: false
---
# Feature scaling: min-max, z-score and robust scaling, and which models care

## Why scale

The deck's house example has bedrooms from 1 to 5 and floor area from 500 to 2 000 square feet. In a Euclidean distance, a difference of
one bedroom counts 1 and a difference of 100 square feet counts 100. The area decides almost every distance, and bedrooms barely
matter, only because of the units. Week 6 met the same problem in KNN.

Scaling puts features on comparable ranges. The deck says the goal is to make each feature "equally important". More precisely, it makes
each feature's *units* stop mattering. How important a feature really is remains for the model to learn.

## Three scalers

For a column x with training statistics:

| scaler | formula | result |
|:--|:--|:--|
| min-max (`MinMaxScaler`) | (x − min) / (max − min) | training values in [0, 1] |
| z-score (`StandardScaler`) | (x − mean) / sd | mean 0, standard deviation 1 |
| robust (`RobustScaler`) | (x − median) / IQR | median 0, interquartile range 1 |

The IQR is the 75th percentile minus the 25th. The notebook describes robust scaling as scaling values "iteratively". There is no
iteration: it is one subtraction and one division, like the other two. It uses the median and IQR because outliers barely move them.

## What an outlier does

The deck's example: 99 values between 0 and 40, and one value of 100. Here are the 99 values spread evenly from 0 to 40, plus the 100:

| scaler | the 99 typical values land in | the outlier lands at |
|:--|:--|--:|
| min-max | 0 to 0.40 | 1.00 |
| z-score | −1.48 to 1.36 | 5.63 |
| robust | −1.00 to 0.98 | 3.95 |

Min-max squeezes the normal values into the bottom 40% of the range, exactly as the deck warns. The deck then says z-score scaling
"avoids the outlier issue". It only reduces it: the outlier still inflates the mean (20.8) and the standard deviation (14.1), and it
still lands far out at 5.6. Robust scaling is the one designed for outliers, because the median (20.2) and the IQR (20.2) hardly notice a
single extreme value. If outliers are errors, fix or remove them. If they are real, robust scaling or a log transform (week 9) helps.

The deck also notes that z-scores do not share an exact range: after scaling, one feature may span −1.5 to 1.5 and another −2 to 2.
That is fine for most models.

## Fit on training rows

A scaler learns statistics, so the rule from lesson 1 applies: `fit` on the training rows, `transform` everything else. Test values may
then fall outside [0, 1] after min-max scaling. That is correct, not a bug. The phone-price notebook fits its `MinMaxScaler` on all 780
phones before splitting (lesson 5).

## Which models care

The wine data (13 features on very different ranges), 5-fold cross-validation (`cv=5`, so the folds differ from week 16's shuffled ones):

| model | raw features | standardised |
|:--|--:|--:|
| KNN (k = 5) | 0.691 | **0.949** |
| decision tree | 0.888 | 0.888 |

- **Need scaling:** KNN, SVMs (week 14), k-means and PCA (distances or variances), and anything trained by gradient descent: linear
  and logistic regression with regularisation, and neural networks. Unscaled features make gradient descent slow or unstable (week 10).
  The Titanic exercise in lesson 6 triggers a `ConvergenceWarning` from `LogisticRegression` partly because age (0–80) sits next to
  0/1 dummy columns.
- **Do not need it:** decision trees and forests. A split asks "is x below t?", and any monotone rescaling keeps the same order, so
  the same splits exist.
- **Ordinary least squares** without regularisation gives the same predictions either way; only the coefficients change units.

## Common mistakes

- Fitting the scaler on all rows, or refitting it on the test rows.
- Believing z-scores make outliers harmless.
- Scaling for a tree model and expecting a gain.
- Scaling one-hot columns with a z-score and then wondering why they are no longer 0/1. Scale numeric columns only, with a
  `ColumnTransformer`.
