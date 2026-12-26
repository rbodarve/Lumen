---
id: w14-05-svm-breast-cancer
title: "SVM on breast-cancer data: why scaling decides both accuracy and speed"
week: 14
order: 5
minutes: 40
objectives:
  - reproduce the course's linear-SVM breast-cancer model and its accuracy, precision and recall
  - measure how feature scaling changes accuracy and training time for linear and RBF SVMs
  - compare models with cross-validation instead of one split
  - check a notebook's comments against the data it describes
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Breast_Cancer_Prediction_using_SVM.ipynb (load, explore, split, train linear SVC, evaluate accuracy, precision, recall)"}
verified: false
---
# SVM on breast-cancer data: why scaling decides both accuracy and speed

The course's first SVM project uses scikit-learn's breast-cancer data, the same data as week 11's logistic-regression workflow: 569
tumours with 30 measurements, labelled malignant (0) or benign (1). The notebook trains a linear SVM and reports three metrics. This
lesson reproduces it, then shows that one missing line, a scaler, changes both the result and the run time.

## The notebook's model

```python
from sklearn import datasets, svm, metrics
from sklearn.model_selection import train_test_split

cancer = datasets.load_breast_cancer()
X_train, X_test, y_train, y_test = train_test_split(cancer.data, cancer.target, test_size=0.3, random_state=109)
clf = svm.SVC(kernel="linear").fit(X_train, y_train)
y_pred = clf.predict(X_test)
```

On its split (171 test tumours):

| Metric | Value |
|---|---|
| Accuracy | 96.5% |
| Precision (benign) | 0.981 |
| Recall (benign) | 0.963 |

A small slip first: the notebook's comment says "print the names of the 13 features", but `cancer.feature_names` has **30**. Comments
copied from another dataset are common. Check them against `X.shape`. The comment above
`precision_score` is also wrong: it repeats the definition of recall. Precision is the share of *predicted* positives that are correct.

## The missing scaler

The 30 features have very different ranges. Some are fractions below 1, while "worst area" reaches 4 254 (and "mean area" 2 501).
Lesson 4 noted that the RBF kernel depends on distances. A linear SVM's margin depends on ‖w‖, which is just as sensitive to scale.
On the same split:

| Model | Accuracy | Precision | Recall | Fit time |
|---|---|---|---|---|
| Linear, raw (notebook) | 96.5% | 0.981 | 0.963 | 1.65 s |
| Linear, scaled | 98.8% | 0.982 | 1.000 | 0.008 s |
| RBF, raw | 92.4% | 0.893 | 1.000 | 0.009 s |
| RBF, scaled | 98.2% | 0.973 | 1.000 | 0.009 s |

Two lessons:

1. **Accuracy.** Scaling lifts the linear SVM from 96.5% to 98.8%, and the RBF SVM from 92.4% to 98.2%. Unscaled, the RBF kernel's
   distances are dominated by the area features, so it effectively ignores the other 28 measurements. An RBF SVM on
   "mean area" and "worst area" alone scores 92.3% in cross-validation, no worse than the unscaled model on all 30 (91.2%).
2. **Speed.** The unscaled linear SVM took hundreds of times longer to train. Its solver must work through a badly conditioned problem,
   the same reason week 10's gradient descent crawled on raw pie data. On larger data, that difference is minutes against hours.

(Times are from one run on one machine. The ratio varies: about 200 in this run and about 600 in another.)

## Cross-validation instead of one split

One split of 171 tumours is noisy. 5-fold cross-validated accuracy on all 569:

| Model | CV accuracy |
|---|---|
| Linear, raw | 94.6% |
| RBF, raw | 91.2% |
| Linear, scaled | 97.2% |
| RBF, scaled | 97.4% |

With scaling, linear and RBF are essentially tied. The data is nearly linearly separable in its 30 dimensions, so the RBF kernel's
extra flexibility buys little. Start with the simpler linear model when the scores are this close: it is faster and its weights
are interpretable.

## The right pipeline

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
model = make_pipeline(StandardScaler(), svm.SVC(kernel="linear"))
```

Inside cross-validation or a grid search, the pipeline re-fits the scaler on each training fold, so no test information leaks
(week 6).

## Which errors?

As in week 11, the costly error is calling a malignant tumour benign. With benign as label 1, that is a **false positive** for the
benign class, so watch **precision for benign**, or recall for malignant (`pos_label=0`). The notebook reports precision and recall
without saying which class is positive. scikit-learn's default positive class is 1, which here is benign. State the positive class
whenever you report these metrics.
