---
id: w11-02-from-regression-to-classification
title: "From regression to classification: the sigmoid, probabilities and the decision boundary"
week: 11
order: 2
minutes: 40
objectives:
  - explain why a straight line fitted to 0/1 labels is a poor classifier
  - compute the sigmoid by hand and read its output as a probability
  - write logistic regression as a linear model inside a sigmoid, and as linear log-odds
  - find the decision boundary where the probability is 0.5
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/Logistic Regression.ipynb (log-odds and probability formulas, toy data)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/Gradient Descent for Logistics Regression.ipynb (visualising the sigmoid function)"}
verified: false
---
# From regression to classification: the sigmoid, probabilities and the decision boundary

Weeks 7-10 predicted numbers: fares, sales, prices. Many questions have yes/no answers instead. Will this user click the ad? Is
this tumour malignant? Is this image a zero? **Logistic regression** is the linear model for such questions. Despite its name, it
is a classifier. This lesson builds it from the pieces you already know.

## Why not fit a line to 0/1?

The course's first logistic notebook makes toy data: 20 points of class 0 with x between 1 and 3, and 20 of class 1 with x between
−0.5 and 1.5. The classes overlap a little between 1 and 1.5.

Fit ordinary linear regression to the labels (with a fixed random seed) and two problems appear:

1. **Outputs leave [0, 1].** The line predicts 1.87 at x = −2 and −0.60 at x = 4. Neither is a probability.
2. **Outliers move the boundary.** Add one easy class-0 point far away, at x = 15. The line tilts to reach it, and the point where
   it crosses 0.5 moves from x ≈ 1.32 to x ≈ 1.53. The new point was never in doubt, yet it changed decisions in the overlap.

Logistic regression fitted to the same data (without a penalty, see lesson 3) puts its boundary at x ≈ 1.255 before and after the outlier. The two values differ only
in the fourth decimal.

## The sigmoid

The fix is to pass the linear score through a squashing function. The **sigmoid** (logistic function) is

```
σ(z) = 1 / (1 + e^(−z))
```

| z | −4 | −2 | −1 | 0 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|---|
| σ(z) | 0.018 | 0.119 | 0.269 | 0.5 | 0.731 | 0.881 | 0.982 |

Its key properties, all visible in the course's sigmoid plot:

- Output is always strictly between 0 and 1.
- σ(0) = 0.5, and the curve is symmetric: σ(−z) = 1 − σ(z).
- Large positive z gives nearly 1; large negative z gives nearly 0. The curve is steepest at z = 0.

## The model

Logistic regression puts the familiar linear score inside the sigmoid:

```
z = b + w₁x₁ + … + w_p x_p        (the score, or logit)
p = σ(z) = P(y = 1 | x)
```

The notebook writes the same model the other way round, as **linear log-odds**:

```
ln( p / (1 − p) ) = β₀ + β₁x
```

`p / (1 − p)` is the **odds**. A probability of 0.8 is odds of 4 to 1, and log-odds ln 4 ≈ 1.386. Solving the log-odds equation
for p gives back the sigmoid. So each coefficient says: one unit more of xⱼ adds wⱼ to the **log-odds** of class 1. Week 12
covers odds in depth with the course's odds-and-probability slides.

## The decision boundary

To turn a probability into a class, threshold it, usually at 0.5:

```
predict 1   if p ≥ 0.5   ⟺   z ≥ 0
```

Because σ(z) = 0.5 exactly when z = 0, the **decision boundary** is where the linear score is zero:

- One feature: the single point x = −b / w.
- Two features: the line b + w₁x₁ + w₂x₂ = 0.
- p features: a flat hyperplane.

On the toy data, scikit-learn without a penalty (`penalty=None`, lesson 3) fits b ≈ 5.00 and w ≈ −3.98. The boundary is at x = 5.00 / 3.98 ≈ 1.255, inside the overlap
region as expected. The negative w means larger x lowers the chance of class 1, which matches how the data was made.
With its default penalty, scikit-learn gives smaller numbers (b ≈ 2.78, w ≈ −2.14) and a boundary at x ≈ 1.296.

So logistic regression is a **linear classifier**: its boundary is straight, even though its probability curve is S-shaped. Week 7's
KNN, by contrast, can draw curved boundaries.

## In scikit-learn

```python
from sklearn.linear_model import LogisticRegression
clf = LogisticRegression().fit(X, y)
clf.predict_proba(X_new)[:, 1]    # P(y = 1)
clf.predict(X_new)                # thresholded at 0.5
clf.decision_function(X_new)      # the score z
```

`predict_proba` returns one column per class; column 1 is the probability of class 1. Keep this in mind for lesson 5: metrics such as
ROC AUC need these probabilities, not the 0/1 predictions.
