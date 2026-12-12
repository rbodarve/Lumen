---
id: w11-01-choosing-predictors
title: "Choosing predictors for multiple regression: the course's seven steps and the sneaker example"
week: 11
order: 1
minutes: 35
objectives:
  - follow the slides' seven-step procedure for building a multiple regression model
  - read a correlation matrix for both predictor-target and predictor-predictor relationships
  - explain why a correlation of −1 between two predictors makes the normal equation singular
  - state why adding predictors can make a model worse
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/Multiple Linear Regression.pdf (steps, correlation, sneaker example, correlation matrix)"}
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/Normal Equation.pdf"}
verified: false
---
# Choosing predictors for multiple regression: the course's seven steps and the sneaker example

Weeks 9 and 10 fitted, tested and solved multiple regression models. The course's lecture slides on the topic come at the end of the
unit and pull it together: a procedure for choosing predictors, and a small example that shows what goes wrong. This lesson works
through both. It is a review week opener; the rest of week 11 starts logistic regression.

## The slides' seven steps

| Step | Task |
|---|---|
| 1 | List the potential predictors and the target. |
| 2 | Collect data on them. |
| 3 | Check each predictor against the target with scatter plots and correlations. |
| 4 | Check the predictors against each other, to find redundant ones. |
| 5 | For each strongly related pair of predictors, keep one. |
| 6 | Fit the best model on the non-redundant predictors. |
| 7 | Use that model to predict. |

The goal, in the slides' words, is predictors that each correlate with the target but **not with one another**. Step 4 is the one
students skip, and week 9's VIF lesson showed why it matters: correlated predictors make coefficients unstable.

The slides add a warning worth memorising: **more predictors do not mean a better model.** Each extra predictor adds a coefficient to
estimate from the same data, and new relationships among predictors. Week 9's model-comparison lesson showed training R² always
rising while honest, cross-validated scores did not.

## The sneaker example

The slides use five days of sneaker sales:

| Orders (demand) | In stock (supply) | Price |
|---|---|---|
| 1 | 5 | 2 |
| 2 | 4 | 4 |
| 3 | 3 | 5 |
| 4 | 2 | 4 |
| 5 | 1 | 5 |

Its correlation matrix:

| | orders | stock | price |
|---|---|---|---|
| **orders** | 1 | −1 | 0.77 |
| **stock** | −1 | 1 | −0.77 |
| **price** | 0.77 | −0.77 | 1 |

Read it in two passes, as steps 3 and 4 say.

1. **Predictors against the target** (the price column): orders 0.77, stock −0.77. Both relate to price, in opposite directions.
2. **Predictors against each other:** orders and stock correlate at exactly **−1**. Each day, stock = 6 − orders.

A correlation of ±1 means one predictor is an exact linear function of the other. Keeping both adds no information. Step 5 says:
keep one.

## You have seen these numbers before

These are the same numbers as week 10's jeepney example (fuel price, water price, fare), with new labels. There the design matrix
with both predictors had rank 2, not 3. `XᵀX` was singular, and `inv`, `solve` and `pinv` gave three different coefficient sets.

Following the seven steps avoids the problem before any matrix is formed. Keep orders only, and the normal equation has a unique
solution:

```
price ≈ 2.2 + 0.6·orders
```

That is week 8's familiar line (m = 0.6, b = 2.2), with the same R² of 0.6. Dropping the redundant predictor cost nothing, because
it carried nothing new.

## Correlation: what the slides define, and what to add

The slides define correlation on a scale from −1 to +1:

- **Positive:** both variables rise together.
- **Negative:** one rises as the other falls.
- **Zero:** no *linear* relationship. The slides' third chart (customer age against price) shows such a cloud.

Two additions from earlier weeks:

1. Correlation measures **linear** association only. A perfect U-shape can have r = 0.
2. Pairwise correlations can miss redundancy among three or more predictors. In week 9's rooms example, no pair correlated above
   0.71, yet one VIF was 51. Use VIF for step 4 when there are more than two predictors.

## The normal-equation slides, in one paragraph

The second slide deck calls linear regression a **parameterised** model: its predictions are fixed by its coefficients. The
normal equation computes the coefficients that minimise the sum of squared errors in one step. Its worked example is the three
points x = 1, 2, 3 and y = 1, 3, 2, which gives θ = (1, 0.5), as you computed by hand in week 10's matrix lesson.
