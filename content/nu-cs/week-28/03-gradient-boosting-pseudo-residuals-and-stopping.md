---
id: w28-03-gradient-boosting-pseudo-residuals-and-stopping
title: "Gradient boosting: why residuals are 'pseudo', and when to stop"
week: 28
order: 3
minutes: 45
objectives:
  - run the first round of gradient boosting on a six-row table by hand
  - explain that a pseudo-residual is the negative gradient of the loss, and compute it for squared and absolute error
  - relate the deck's stopping rule to early stopping on a validation set
  - pick the number of trees from staged predictions
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/2.5 - Boosting Algorithms/Gradient Boost_2025-03-20.pdf (what is gradient boost, six-row height, colour, gender and weight table, average 71.2, pseudo-residuals, tree on residuals, learning rate 0.1, repeat until the maximum number of trees or no improvement)"}
  - {id: nu-ccadmacl, scope: "Course Materials/2.5 - Boosting Algorithms/activity_2025-03-20.pdf (pen-and-paper exercise: ten students, 4-leaf trees, learning rate 0.1 for three rounds, then 0.5 or more)"}
verified: false
---
# Gradient boosting: why residuals are 'pseudo', and when to stop

Week 24 worked through gradient boosting for regression by hand. This week's deck walks the same algorithm on a six-person table (height, favourite colour, gender, weight), and the pen-and-paper activity is the ten-student version you already solved. This lesson adds two things the deck states without explaining: what "pseudo" means, and how to decide when to stop.

## Round one on the deck's table

The six weights are 88, 76, 56, 73, 77 and 57 kg. Their mean, 71.17 (the deck rounds to 71.2), is the first prediction for everyone. The residuals, observed minus predicted, are:

16.8, 4.8, −15.2, 1.8, 5.8 and −14.2.

A small tree is fitted to these residuals using height, colour and gender. Each leaf predicts the **average** residual of the rows that land in it. The new prediction is the old one plus the learning rate times the leaf value. If the first person's leaf holds only that person, the new prediction is 71.2 + 0.1 × 16.8 = 72.9. That is closer to 88, but only a little, which is the point of a small learning rate. Then new residuals are computed and the next tree is fitted to them.

## What "pseudo" means

The deck says the term "pseudo-residual" comes from linear regression, where the difference between observed and predicted values is called a residual. It adds that "pseudo" is a reminder that this is gradient boosting, not linear regression. That explains "residual", but it does not say why the word "pseudo" fits.

Gradient boosting minimises a loss L(y, F) by **gradient descent in function space**. Each round, it fits a tree to the **negative gradient** of the loss with respect to the current predictions:

$$r_i = -\frac{\partial L(y_i, F(x_i))}{\partial F(x_i)}.$$

For squared error, L = ½(y − F)², the negative gradient is y − F: exactly the ordinary residual. That is why the deck's numbers look like residuals. For other losses it is something else:

- **absolute error**, L = |y − F|: the negative gradient is sign(y − F), so every row pushes with the same force of +1 or −1, and outliers lose their pull;
- **log loss** for classification: the negative gradient is y − p, the label minus the predicted probability.

They play the role of residuals without being residuals; hence "pseudo". This is what lets one algorithm handle regression, robust regression and classification.

## When to stop

The deck stops at the maximum number of trees, or when more trees no longer reduce the residuals significantly. The second condition needs care. On the **training** data, adding trees almost always improves the fit: boosting will keep driving residuals toward zero, which ends in overfitting. Improvement must be measured on data the trees were not fitted to.

scikit-learn does this for you:

```python
from sklearn.ensemble import GradientBoostingRegressor

gb = GradientBoostingRegressor(n_estimators=2000, learning_rate=0.05,
                               validation_fraction=0.1, n_iter_no_change=20, random_state=0)
gb.fit(X_train, y_train)
print(gb.n_estimators_)        # trees actually built before stopping
```

It holds back 10% of the training rows and stops when 20 rounds in a row fail to improve the score on them.

You can also fit a fixed number of trees and look back. `staged_predict` yields the prediction after 1, 2, 3, ... trees, so one pass over a validation set shows the whole error curve. The best number of trees is where that curve is lowest.

## Learning rate and number of trees

The activity asks you to repeat it with a learning rate of 0.5 or more. You will see the predictions reach the targets in fewer rounds. On ten students and three rounds that looks like a win. On real data it usually is not: a large learning rate fits the noise faster too. The standard practice is a small learning rate (0.01 to 0.1) with early stopping to set the number of trees. A smaller rate needs more trees, and usually ends at a lower validation error.
