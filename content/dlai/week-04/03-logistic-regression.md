---
id: w04-03-logistic-regression
title: "Logistic regression: predict a class"
week: 4
order: 3
minutes: 50
objectives:
  - explain why a straight line is a poor classifier
  - turn a score into a probability with the sigmoid
  - find the decision boundary of a model
  - train a logistic regression with the log loss
sources:
  - {id: dlai-slides-mls, scope: "C1_W3.pdf p. 2-24 (classification, sigmoid, decision boundary, logistic loss), p. 25-28 (gradient descent)"}
verified: false
---
# Logistic regression: predict a class

Is this message spam? Will the customer leave? The answer is yes or no, written as 1 or 0. In spite of its name, **logistic regression**
is a model for such questions. It is also the last layer of most neural networks that classify.

## Why not a straight line?

Take a tumor size x and the class y: 0 for benign, 1 for malignant.

| x | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| y | 0 | 0 | 0 | 1 | 1 | 1 |

Fit a line, and say "1" if it is at least 0.5. The line crosses 0.5 at x = 3.5, so all six are right. It looks good.

Now add one more patient: x = 20, y = 1. This case is easy and should change nothing. But the line must bend towards it, and it now
crosses 0.5 at x = 4.31. The patient with x = 4 is now classified as benign. An **easy, correct** example made the model worse.

Also, the line gives −0.14 for x = 1 and 1.14 for x = 6 (first fit). These cannot be probabilities.

## The sigmoid: from a score to a probability

Keep the linear part as a **score** z (also called the logit). Then press it into the range from 0 to 1 with the **sigmoid**:

$$z = \mathbf{w} \cdot \mathbf{x} + b \qquad \hat{p} = g(z) = \frac{1}{1 + e^{-z}}$$

| z | −3 | −1 | 0 | 1 | 3 | 5 |
|---|---|---|---|---|---|---|
| g(z) | 0.047 | 0.269 | 0.5 | 0.731 | 0.953 | 0.993 |

The output is the model's probability of class 1, given the input. If it is 0.7, then class 0 has 0.3.

A far example such as x = 20 is now no problem: its probability is almost 1 already, so it hardly pulls the curve.

## The decision boundary

To get a class, choose a **threshold**, often 0.5. The sigmoid is 0.5 exactly at z = 0. So:

$$\hat{y} = 1 \quad \text{if} \quad \mathbf{w} \cdot \mathbf{x} + b \ge 0$$

The points with z = 0 are the **decision boundary**. With $z = x_1 + x_2 - 3$ the boundary is the line $x_1 + x_2 = 3$. A point such as
(1, 1) lies on the side of class 0, and (2, 2) on the side of class 1.

The boundary is straight in the features that you give to the model. Add squares, and it can bend: $z = x_1^2 + x_2^2 - 1$ gives a
circle.

**The threshold is your decision, not part of the training.** If a missed tumor is much worse than a false alarm, use a lower one, such
as 0.2. Lesson 6 shows how to choose it.

## The loss

Week 3 gave the log loss: minus the logarithm of the probability that the model gave to the true class.

$$L = \begin{cases} -\ln(\hat{p}) & \text{if } y = 1 \\ -\ln(1 - \hat{p}) & \text{if } y = 0 \end{cases}$$

The slides write the same in one line: $-y \ln \hat{p} - (1 - y) \ln(1 - \hat{p})$. One of the two parts is always 0. The cost is the mean
over all examples.

Why not the squared error? With the sigmoid inside, its cost has flat areas and can have several valleys. There gradient descent can get
stuck. The log loss gives one bowl.

## The gradient looks familiar

With the chain rule, almost everything cancels:

$$\frac{\partial J}{\partial w_j} = \frac{1}{m} \sum_{i=1}^{m} (\hat{p}^{(i)} - y^{(i)})\, x_j^{(i)} \qquad
\frac{\partial J}{\partial b} = \frac{1}{m} \sum_{i=1}^{m} (\hat{p}^{(i)} - y^{(i)})$$

It is the same formula as for linear regression: error times input. Only the prediction is computed in another way. So everything from
the last lesson still applies: scale the features, and watch the cost curve.

## A complete example

Eight students, with the hours of study and the result of the exam:

| Hours | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Passed | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 1 |

```python
import numpy as np

hours = np.arange(1, 9)
passed = np.array([0, 0, 0, 1, 0, 1, 1, 1])
w = b = 0.0
for _ in range(20_000):
    p = 1 / (1 + np.exp(-(w * hours + b)))
    error = p - passed
    w, b = w - 0.1 * (error * hours).mean(), b - 0.1 * error.mean()
print(round(w, 3), round(b, 3))    # 1.282 -5.77
print(round(-b / w, 2))            # 4.5   the decision boundary
```

At the start all weights are 0, so every probability is 0.5 and the cost is ln 2 = 0.693. At the end the cost is 0.313. It cannot reach 0,
because the students with 4 and 5 hours contradict each other. For them the model says 0.345 and 0.655. That is honest: near the
boundary it is not sure.

**Read the weight.** One more hour adds 1.282 to the score. So the **odds** p / (1 − p) are multiplied by $e^{1.282} = 3.6$. The probability
itself does not grow by a fixed amount.

If one boundary separates the classes perfectly, the cost can always fall a little more with larger weights. Then the weights grow
without end. The next lesson has the remedy.

## In practice

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression().fit(hours.reshape(-1, 1), passed)
print(model.predict_proba([[6]]))    # about [[0.214 0.786]]: probabilities of class 0 and class 1
print(model.predict([[6]]))          # [1]: the class, with the threshold 0.5
```

The weight is smaller than above, 0.868 in place of 1.282, because scikit-learn adds a penalty by default (lesson 4).

For more than two classes, each class gets its own score, and the **softmax** replaces the sigmoid. The probabilities then add up to 1.

## A correction for the slides

On C1_W3.pdf p. 28, the exponent in the last formula is $-\mathbf{w} \cdot \mathbf{x} + b$. The minus must also apply to $b$:
$-(\mathbf{w} \cdot \mathbf{x} + b)$, as on p. 8 and p. 26.

## Summary

- A line is a poor classifier: far, easy examples move its boundary, and its output is not a probability.
- Logistic regression = linear score + sigmoid. The boundary is where the score is 0.
- Train with the log loss. The gradient is again error times input.
- The model gives a probability. The threshold is a separate decision.
