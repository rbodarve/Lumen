---
id: w12-06-linear-vs-logistic-review
title: "Linear vs logistic regression side by side, and a review of weeks 7-12"
week: 12
order: 6
minutes: 40
objectives:
  - compare linear and logistic regression on task, output, fitting method, loss and evaluation
  - recognise both as generalised linear models sharing the gradient Xᵀ(y − prediction)
  - choose the right model and metric for a new problem
  - apply a checklist of pitfalls collected from the course notebooks
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/Introduction to Logistic Regression.pdf (linear regression vs logistic regression table)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/Logistic Regression (Math).pdf (maximum likelihood estimation)"}
verified: false
---
# Linear vs logistic regression side by side, and a review of weeks 7-12

This week closes the course's regression units. The introduction slides end with a three-row comparison of linear and logistic
regression. This lesson expands that table, shows how closely the two models are related, and gathers the practical lessons of the
last six weeks into one checklist.

## The comparison, expanded

The slides' rows come first; the rest are additions from weeks 8-12.

| | Linear regression | Logistic regression |
|---|---|---|
| Task (slides) | Regression: predict a number | Classification: predict a class (with a probability) |
| Shape (slides) | Best-fit line or plane | S-curve; a line on the log-odds scale |
| Fitting (slides) | Least squares | Maximum likelihood |
| Output | Any real number | Probability in (0, 1), then a class by threshold |
| Loss | Mean squared error | Log loss (cross-entropy) |
| Closed form | Yes: normal equation | No: iterative (gradient methods, lbfgs) |
| Coefficient meaning | Change in y per unit of x | Change in log-odds per unit; e^w is the odds ratio |
| Fit measure | R², adjusted R² | Pseudo-R² (McFadden), log loss |
| Evaluation | RMSE, MAE, R² on test data | Accuracy, precision, recall, F1, ROC AUC on test data |
| Regularised version | Ridge, lasso (week 8) | Default L2 with C; L1 available |

One wording fix: the slides say the estimation methods are used for "estimation of accuracy". They are used to estimate the
**coefficients**. Accuracy is measured afterwards, on held-out data.

## One family

The two models are closer than the table suggests. Both are **generalised linear models**: a linear score `z = b + w·x` tied
to the prediction by a **link function**: link(prediction) = z.

- Linear regression: the prediction is z itself (identity link). Noise is assumed normal.
- Logistic regression: the prediction is σ(z), because logit(prediction) = z (logit link). Labels are assumed Bernoulli (0/1).

And their gradients have the same form:

```
linear:    ∇ (−½ SSE) = Xᵀ (y − Xθ)
logistic:  ∇ LL       = Xᵀ (y − σ(Xθ))
```

Error times input, summed over rows. The gradient-descent code you wrote in week 10 becomes logistic regression by adding one
sigmoid. A neural network's output layer for classification is exactly this logistic or softmax layer, which is why these weeks
matter for the deep-learning subjects later in the curriculum.

Least squares *is* maximum likelihood for linear regression, if the noise is normal. So the slides' contrast, least squares versus
maximum likelihood, is really "maximum likelihood under two different noise models".

## Choosing a model and a metric

| Target | Model to start with | Report |
|---|---|---|
| Continuous number (price, fare) | Linear regression (ridge if many features) | RMSE or MAE plus R², against the mean-only baseline |
| Yes/no | Logistic regression | Confusion matrix, precision/recall, ROC AUC, against the majority and one-rule baselines |
| One of several classes | Softmax logistic regression | Accuracy plus per-class recall and the confusion matrix |
| Yes/no where probabilities matter | Logistic regression | Log loss, and check calibration |

## The checklist

Each item below is a pitfall from a course notebook. Earlier lessons covered each one in detail.

**Data**
1. Ask why values are missing before filling them. Fill using training statistics only (week 12).
2. Check predictor–predictor correlation and VIF. Drop exact duplicates such as stock = 6 − orders (weeks 9, 11).
3. One-hot encode categories; drop one dummy if the model has an intercept and no penalty (week 8).

**Fitting**
4. Standardise features before any gradient method. Raw pie data needed 88 722 epochs instead of 21 (week 10).
5. Prefer `lstsq` to `inv`. A singular `XᵀX` may not raise an error (week 10).
6. Unpenalised logistic regression on separable data never converges. Keep the default penalty (week 11).
7. Check `n_iter_` and convergence warnings. An early stop can even flip a coefficient's sign (week 10).

**Evaluation**
8. Never score on the training rows alone. Use a test split or cross-validation (weeks 7, 9).
9. Always show a baseline: the mean, the majority class, or a one-line rule (weeks 8, 12).
10. `confusion_matrix(y_true, y_pred)`, in that order (week 12).
11. ROC AUC needs probabilities, not labels (week 11).
12. Accuracy misleads with imbalanced classes. Look at recall and precision (weeks 6, 11).

**Code**
13. Test hand-written models attribute by attribute against scikit-learn (week 10's swapped `coef_`).
14. Replace removed APIs: `penalty='none'`, `np.int`, `plot_confusion_matrix`. Use `penalty=None` (`C=np.inf` from scikit-learn 1.8),
    `int` and `ConfusionMatrixDisplay` (weeks 11-12).

Next week the course moves on to Naive Bayes, a probabilistic classifier built on conditional probability rather than a linear
score.
