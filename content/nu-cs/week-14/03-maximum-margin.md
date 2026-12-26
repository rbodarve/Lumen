---
id: w14-03-maximum-margin
title: "Support vector machines: the maximum-margin boundary and its support vectors"
week: 14
order: 3
minutes: 40
objectives:
  - explain why many lines separate two classes and which one an SVM picks
  - fit a hard-margin linear SVM and read coef_, intercept_ and support_vectors_
  - verify that support vectors sit exactly on the margin (score ±1)
  - show that points beyond the margin do not change the model
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Support_Vector_Machines_In_Depth.ipynb (motivating SVMs, maximizing the margin, fitting a support vector machine)"}
verified: false
---
# Support vector machines: the maximum-margin boundary and its support vectors

Logistic regression finds a linear boundary by maximising likelihood: every training point pulls on it. A **support vector machine**
(SVM) asks a geometric question instead: of all the lines that separate the classes, which one leaves the widest gap? The course's
"SVM in depth" notebook builds the idea with two blobs of points. This lesson follows it with exact numbers.

## Many separating lines

The notebook makes 50 points in two well-separated clusters (`make_blobs(n_samples=50, centers=2, random_state=0,
cluster_std=0.60)`). It then draws three different lines that all separate the training points perfectly. A new point in the gap
would be classified differently by each line. "Separates the training data" does not pin down a boundary. We need a tie-breaker.

## The margin

The SVM's tie-breaker is the **margin**: the width of the empty band around the boundary, out to the nearest points of either class.
The SVM picks the boundary with the **widest** margin. The intuition: a boundary far from all training points is less likely to be
crossed by small changes in new data.

From lesson 2: if the nearest points have score w·x + b = ±1, the margin is 2/‖w‖. So the hard-margin SVM solves

```
minimise ½‖w‖²    subject to   yᵢ (w·xᵢ + b) ≥ 1   for every training point
```

with labels yᵢ ∈ {−1, +1}. Every point must be on its correct side, at least one score unit away from the boundary.

## Fitting it

The notebook uses a linear kernel and a huge C, which makes the margin "hard": no violations allowed. Lesson 4 explains C.

```python
import numpy as np
from sklearn.svm import SVC

# X, y: the notebook's points
model = SVC(kernel="linear", C=1e10).fit(X, y)
model.coef_, model.intercept_      # w ≈ (0.235, −1.413), b ≈ 3.296
2 / np.linalg.norm(model.coef_)    # margin width ≈ 1.397
model.support_vectors_             # three points
```

## Support vectors

Only **three** of the 50 points touch the margin: (0.44, 3.12), (2.34, 3.43) and (2.06, 1.97). They are the **support vectors**.
Their decision scores are −1, −1 and +1, up to the solver's small tolerance:

```python
model.decision_function(model.support_vectors_)    # ≈ [-1., -1., 1.]
```

The boundary is determined entirely by these points. The other 47 lie strictly outside the margin, with constraints that are
"slack" and do not affect the solution.

## Points far away do not matter

The notebook demonstrates this by fitting on the first 60 and then the first 120 points of a 200-point blob dataset. Both fits give
the same model: w ≈ (0.592, −1.805), b ≈ 4.36, with three support vectors. The 60 extra points all landed outside the margin, on their
correct side, so they changed nothing. A new point inside the margin does change the model: with all 200 points, w becomes
(0.587, −2.226).

Contrast this with logistic regression and least squares, where every point contributes to the fit, and a far-away outlier can still
tug on the boundary (week 11 showed that effect for linear regression on 0/1 labels).

## Why "support vector"?

In the solution, w is a weighted sum of training points:

```
w = Σᵢ αᵢ yᵢ xᵢ
```

The weights αᵢ are zero for every point except the support vectors. The model "rests on" those few vectors, which is where the name
comes from. scikit-learn stores the nonzero αᵢyᵢ in `dual_coef_`. Because predictions only need inner products between a new point
and the support vectors, the kernel trick in lesson 4 can replace those inner products with something richer.

## Strengths and costs

The notebook's summary, paraphrased:

- **Compact:** the model is defined by a handful of support vectors.
- **Robust in high dimensions:** it works even with more features than samples, since only points near the margin matter.
- **Flexible with kernels** (lesson 4).
- **Costly for large n:** training scales between O(n²) and O(n³) in the number of samples. For hundreds of thousands of rows, SVMs
  become slow.
- **No native probabilities:** `predict_proba` requires `probability=True`, which adds an internal cross-validation step.
  scikit-learn 1.9 deprecates that option and 1.11 removes it. The replacement is `CalibratedClassifierCV(SVC(), ensemble=False)`.
