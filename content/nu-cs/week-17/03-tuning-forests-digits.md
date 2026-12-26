---
id: w17-03-tuning-forests-digits
title: "Random forests on the digits: how many trees, how many features, and reading the report"
week: 17
order: 3
minutes: 40
objectives:
  - classify the 8 × 8 digit images with a random forest and read its per-class results
  - show how accuracy grows with the number of trees and then levels off
  - compare max_features settings by out-of-bag score and explain why √p usually wins
  - spot the swapped arguments in the notebook's classification_report call
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/Random_Forests_In_Depth.ipynb (example: random forest for classifying digits, summary)"}
verified: false
---
# Random forests on the digits: how many trees, how many features, and reading the report

The notebook's final example classifies the handwritten digits from week 14: 1 797 images of 8 × 8 pixels, so 64 features, ten
classes. It is a better showcase for forests than the blobs, because 64 features give the per-node feature sampling room to work.

## The notebook's model

```python
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

digits = load_digits()
Xtrain, Xtest, ytrain, ytest = train_test_split(digits.data, digits.target, random_state=0)
model = RandomForestClassifier(n_estimators=1000, random_state=0).fit(Xtrain, ytrain)
```

The default split holds out 25%: 450 test images. The notebook sets no `random_state` for the forest; with seed 0 the 1 000-tree
forest reaches **97.8%** test accuracy and trains in about 3 seconds on one core. On its own 450 test images, week 14's tuned SVM
reached 98.0% and a default `SVC()` 98.7%, so all three are in the same range.

## Reading the report, and a swapped call

The notebook prints

```python
print(metrics.classification_report(ypred, ytest))
```

scikit-learn's signature is `classification_report(y_true, y_pred)`: the true labels come **first**. Swapping them does not crash. It
silently exchanges precision and recall for every class, because precision divides by predicted counts and recall by true counts.
On this forest:

| digit | precision (correct call) | recall (correct call) | the swapped call reports |
|--:|--:|--:|:--|
| 7 | 0.960 | 1.000 | precision 1.000, recall 0.960 |
| 8 | 0.978 | **0.938** | precision 0.938, recall 0.978 |

The correct reading: the forest misses about 6% of real eights (lowest recall of all ten digits), while almost everything it calls an
eight is one. The swapped report, which is what the notebook's saved output shows, puts the weakness on the wrong side. The notebook's confusion matrix, `confusion_matrix(ytest,
ypred)`, has the arguments in the right order; its heatmap then transposes the matrix (`mat.T`) and labels the axes to match. Week 12
met the same argument-order trap.

## How many trees?

Test accuracy against the number of trees (same split, seed 0):

| n_estimators | test accuracy |
|--:|--:|
| 1 | 0.780 |
| 10 | 0.940 |
| 100 | 0.976 |
| 1 000 | 0.978 |

One tree is a weak 78%. Ten trees jump to 94%. After 100 the curve is nearly flat: the extra 900 trees add 0.2 points (one image of 450) and ten times the
training time. More trees never hurt accuracy in expectation; they only cost time and memory. A practical rule is to raise
`n_estimators` until the out-of-bag or validation score stops moving.

## How many features per split?

`max_features` sets how many of the 64 features each node may consider. With 200 trees, compared by out-of-bag score (computed on the
training images only) and by test score:

| max_features | features per split | OOB accuracy | test accuracy |
|:--|--:|--:|--:|
| "sqrt" (default) | 8 | 0.971 | 0.982 |
| "log2" | 6 | 0.971 | 0.978 |
| 0.3 | 19 | 0.968 | 0.969 |
| 0.5 | 32 | 0.961 | 0.967 |
| None (all = bagging) | 64 | 0.936 | 0.956 |

Using all 64 features turns the forest into plain bagging, and it is the worst setting by 3.5 OOB points. With every feature available,
most trees choose the same strong pixels near the root and make similar mistakes. Restricting each node to 8 random pixels forces
variety. This is the decorrelation that the blobs (two features) could not show.

The OOB scores rank the five settings in the same order as the test set ("sqrt" and "log2" tie on OOB). That is the point of
OOB: it lets you tune without
touching the test images.

## What to tune, in order

1. `n_estimators`: enough that the OOB score is stable (often 100–500).
2. `max_features`: try "sqrt", "log2" and a fraction such as 0.3.
3. `min_samples_leaf` or `max_depth`: only if the forest overfits noisy data; forests usually need less pruning than single trees.

## Common mistakes

- Passing `(y_pred, y_true)` to a metric. Precision and recall trade places with no warning.
- Setting `max_features=None` "to use all the information". It removes the forest's main advantage over bagging.
- Comparing settings on the test set when the OOB score is free.
