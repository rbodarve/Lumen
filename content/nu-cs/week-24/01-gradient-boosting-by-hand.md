---
id: w24-01-gradient-boosting-by-hand
title: "Gradient boosting by hand: residuals, leaves and the learning rate"
week: 24
order: 1
minutes: 45
objectives:
  - compute the first rounds of gradient boosting for regression by hand
  - explain why a leaf predicts the mean residual of its samples
  - show how the learning rate shrinks each step and why many trees are needed
  - spot a boosting shortcut that updates each sample with its own residual
sources:
  - {id: nu-ccadmacl, scope: "Activities/Gradient Activity.ipynb (ten-student grades data, fixed tree on midterm, hours and attendance, R1/RN/predict functions, P1 and P2)"}
  - {id: nu-ccadmacl, scope: "Activities/Gradient-Activity.ipynb (the earlier version without the tree)"}
verified: false
---
# Gradient boosting by hand: residuals, leaves and the learning rate

Advanced Machine Learning starts where week 17 stopped. A random forest grows many deep trees **in parallel** and averages them. **Gradient boosting** grows small trees **in sequence**. Each new tree corrects the errors that the trees before it left.

## The algorithm for squared error

The course activity predicts a final grade from midterm grade, study hours and attendance for ten students. With squared-error loss, boosting is:

1. Start with a constant: $F_0 = \bar{y}$, the mean target.
2. Compute the residuals $r_i = y_i - F_{m-1}(x_i)$. For squared error, the residual is the negative gradient of the loss. That is where the name comes from.
3. Fit a small regression tree to the residuals. Each leaf predicts the **mean residual** of the samples in it. The mean minimises the squared error inside the leaf.
4. Update every prediction: $F_m(x) = F_{m-1}(x) + \eta \cdot \text{leaf}_m(x)$, with learning rate $\eta$.
5. Repeat from step 2.

## The activity's numbers

The final grades are 78, 82, 64, 92, 55, 88, 70, 76, 58 and 94, so $F_0 = 75.7$.

The activity's tree splits on midterm > 70. Then it splits on hours > 14 on the left branch and on attendance > 70 on the right branch:

| Leaf | Rule | Students (finals) | Residuals | Leaf value |
|---|---|---|---|---|
| 0 | midterm > 70, hours > 14 | 92, 88, 94 | 16.3, 12.3, 18.3 | 15.63 |
| 1 | midterm > 70, hours ≤ 14 | 82, 76 | 6.3, 0.3 | 3.30 |
| 2 | midterm ≤ 70, attendance > 70 | 78, 64, 70 | 2.3, −11.7, −5.7 | −5.03 |
| 3 | midterm ≤ 70, attendance ≤ 70 | 55, 58 | −20.7, −17.7 | −19.20 |

With $\eta = 0.1$, the student with final 92 moves from 75.7 to $75.7 + 0.1 \times 15.63 = 77.26$. Every student in leaf 0 gets the same step. A tree can only say "this group is about 15.6 too low". It cannot give a separate correction to each student.

## Why the learning rate matters

With $\eta = 0.1$, one tree removes only a tenth of the error. That looks wasteful, but it is the point of **shrinkage**. Small steps let later trees, fitted to different residual patterns, share the work. Then no single tree's mistakes dominate. The usual rule of thumb follows: a smaller learning rate needs more trees and usually generalises better.

Suppose you keep the *same* tree in every round. Then the mean residual in a leaf shrinks by a factor $(1 - \eta)$ each round, so the leaf values are $15.63, 14.07, 12.66, \dots$. After $M$ rounds the leaf's prediction is

$$F_M = F_0 + \text{leaf}_1 \left(1 - (1 - \eta)^M\right),$$

which tends to the mean final of that leaf (91.33 for leaf 0). A fixed tree can never do better than its own leaf means. Real boosting refits a **new** tree on the new residuals in every round, so the splits change as the errors change.

## Auditing the activity

The activity gets step 1 to step 4 right for the first round: `R1` subtracts $\eta$ times the leaf value. Two later shortcuts are not boosting.

- **`RN` multiplies each student's own residual by $(1 - \eta)$.** That is true for the *leaf mean*, not for each student. In leaf 2, student 1's residual after round 1 is $2.3 - 0.1 \times (-5.03) = 2.80$. Round 2 subtracts $0.1 \times$ the new leaf mean $(-4.53)$, which gives 3.26. The shortcut gives $2.80 \times 0.9 = 2.52$ and moves the residual the wrong way.
- **`predict` for $P_2$ adds $\eta$ times each student's own residual `r1[i]`.** That step uses no tree. It moves each training prediction toward its own label, so the training error falls, but it learns nothing that applies to a new student. A new student has no residual. A prediction must come from tree leaves, which depend only on the features.

Rounding every intermediate value to two decimals is a third, smaller issue. Keep full precision and round only what you display.

## Where this goes

This week's later lessons use the same idea at scale: `GradientBoostingRegressor` and XGBoost (lesson 02) fit hundreds of depth-3 to depth-7 trees with $\eta$ between 0.01 and 0.3. For other losses, step 2 uses the negative gradient of that loss in place of the plain residual. XGBoost also uses the second derivative to set the leaf values.
