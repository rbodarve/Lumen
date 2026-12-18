---
id: w04-01-supervised-learning-regression
title: "Supervised learning and linear regression"
week: 4
order: 1
minutes: 45
objectives:
  - tell regression from classification
  - write a linear model with one feature and with many
  - compute the squared error cost, and read it as a function of the weights
  - compare a model with a simple baseline
sources:
  - {id: dlai-slides-mls, scope: "C1_W1.pdf p. 10-18 (supervised learning), p. 29-44 (linear regression and its cost); C1_W2.pdf p. 14-15 (many features, normal equation)"}
verified: false
---
# Supervised learning and linear regression

In **supervised learning** you show the computer examples with the right answers. It learns a rule that gives answers for new inputs.
Week 3 gave you the mathematics. This week you use it to build models and to find out whether they are any good.

## Two kinds of answers

| | Regression | Classification |
|---|---|---|
| The answer is | a number | one of a few categories |
| Example | delivery time in minutes | spam or not spam |
| First model to try | linear regression | logistic regression (lesson 3) |

Look at the **meaning** of the answer, not at its type. A postal code is written with digits, but it is a category: code 2000 is not
twice code 1000.

## The words you need

A courier writes down four trips:

| Distance x (km) | Time y (min) |
|---|---|
| 1 | 12 |
| 2 | 15 |
| 4 | 23 |
| 5 | 26 |

- This table is the **training set**. It has $m = 4$ **examples**.
- $x$ is the **feature** (input), and $y$ is the **target** or label (right answer).
- $x^{(2)}$ is the feature of the second example. The small number in brackets is an index, not a power.
- $\hat{y}$ ("y hat") is the answer of the model, the **prediction**.

## The model

Linear regression draws a straight line:

$$\hat{y} = wx + b$$

The **weight** $w$ says how much the prediction grows for each kilometre. The **bias** $b$ is the prediction for 0 km. Together they are
the **parameters**. Training means: find good values for them.

With several features, each one has its own weight. Then the line becomes a dot product (week 3, lesson 2):

$$\hat{y} = w_1 x_1 + w_2 x_2 + \dots + b = \mathbf{w} \cdot \mathbf{x} + b$$

In code, all examples go into one matrix, with one row per example and one column per feature. One multiplication gives all the
predictions:

```python
import numpy as np

X = np.array([[1.0, 0], [2, 1], [4, 0], [5, 1]])   # distance, rush hour (0/1)
w = np.array([3.5, 2.0])
b = 8.0
print(X @ w + b)    # [11.5 17.  22.  27.5]
```

Read the weights: 3.5 minutes per kilometre, and 2 minutes more in the rush hour.

## The cost: how bad is this line?

The **squared error cost** is half the mean of the squared errors:

$$J(w, b) = \frac{1}{2m} \sum_{i=1}^{m} \left(\hat{y}^{(i)} - y^{(i)}\right)^2$$

The half only makes the derivative shorter. It does not change which line is best.

Keep two pictures apart. In the first, the data are fixed points and the line moves. In the second, every line is **one point**, and the
height is its cost. For $b = 8$:

| w | Predictions | Cost J |
|---|---|---|
| 2 | 10, 12, 16, 18 | 15.75 |
| 3 | 11, 14, 20, 23 | 2.50 |
| 4 | 12, 16, 24, 28 | 0.75 |
| 5 | 13, 18, 28, 33 | 10.50 |

The cost falls and then rises again: a bowl, with its lowest point between 3 and 4. The best line has $w = 3.6$ and $b = 8.2$, with the
cost 0.05.

To find it, use gradient descent (week 3, lesson 7). For linear regression there is also an exact solution, the **normal equation**.
Libraries solve it for you:

```python
import numpy as np

x = np.array([1.0, 2, 4, 5])
y = np.array([12.0, 15, 23, 26])
w, b = np.polyfit(x, y, 1)
print(round(w, 2), round(b, 2))    # 3.6 8.2
```

The exact solution exists only for linear regression, and it becomes slow with very many features. Gradient descent works for almost
every model.

## Is the cost good? Compare with a baseline

A cost of 0.05 says little alone. Compare the model with the simplest rule that you can think of, the **baseline**. For regression:
always predict the mean of the training targets. Here that is 19 minutes.

| Rule | Mean squared error |
|---|---|
| always 19 minutes | 32.5 |
| the line | 0.1 |

The share of the baseline error that the model removes is called **R²**: 1 − 0.1 / 32.5 = 0.997. A value of 1 is perfect, and 0 is no
better than the mean. On new data it can even be negative.

Four points on the training set prove nothing about new trips. Lesson 5 shows how to test a model honestly.

## Where the line ends

The model has seen trips from 1 to 5 km. For 3 km it predicts 19 minutes, which is believable. For 50 km it predicts 188 minutes. But
on a trip like that the courier takes the highway. Going outside the range of the training data is called **extrapolation**. The model
gives no warning, so your code must check the range.

## A note on the slides

The first house (2104 square feet) costs 400 on C1_W1.pdf p. 31-32, but 460 on p. 36. It is the same table with a typing error. Nothing
else depends on it.

## Summary

- Regression predicts a number, classification a category.
- A linear model is a weighted sum of the features plus a bias. In code: `X @ w + b`.
- The cost is a function of the weights. Training looks for its lowest point.
- Always compare with a baseline, and do not trust predictions outside the range of the data.
