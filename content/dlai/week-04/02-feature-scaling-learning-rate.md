---
id: w04-02-feature-scaling-learning-rate
title: "Feature scaling and the learning rate"
week: 4
order: 2
minutes: 45
objectives:
  - explain why features with different ranges slow gradient descent down
  - scale features with the mean and the standard deviation of the training set
  - read a cost curve and find a good learning rate
  - add a useful feature that is made from other features
sources:
  - {id: dlai-slides-mls, scope: "C1_W2.pdf p. 16-30 (feature scaling, convergence, learning rate), p. 31-32 (feature engineering)"}
verified: false
---
# Feature scaling and the learning rate

Gradient descent is a short loop, but in practice it often seems not to work. Very often the reason is not the model. It is the
**scale** of the inputs. This lesson shows the problem, the repair, and the curve that tells you what is happening.

## The problem: one feature is much larger

Six flats, with the rent depending on the size and the number of rooms:

| Size (m²) | Rooms | Rent |
|---|---|---|
| 50 | 1 | 107 |
| 70 | 2 | 142 |
| 80 | 3 | 171 |
| 100 | 3 | 200 |
| 120 | 4 | 239 |
| 60 | 2 | 131 |

The best possible cost for a linear model is 1.10. Now start gradient descent at zero:

| Learning rate | Steps | Cost |
|---|---|---|
| 0.001 | 6 | above 10¹² : it diverges |
| 0.0002 | 100 | 17.31 |
| 0.0002 | 1,000 | 16.98 |
| 0.0002 | 100,000 | 3.20 |

A larger rate explodes, and the small one is still not there after 100,000 steps. Why?

The slope for a weight is "mean of error times **input**". Sizes are around 80 and rooms around 2.5. So the slope for the size is about 30
times as large. The cost is not a round bowl but a long, narrow valley. The steep walls allow only tiny steps, and along the flat
floor tiny steps take forever.

## The repair: put all features on one scale

**Z-score normalization** (also called standardization) subtracts the mean and divides by the standard deviation, for each column:

$$x_{\text{scaled}} = \frac{x - \mu}{\sigma}$$

Here the size has μ = 80 and σ = 23.80, and the rooms have μ = 2.5 and σ = 0.957. A flat with 120 m² and 4 rooms becomes (1.68, 1.57).
This is the z-score from week 3.

The same data, the same start, with scaled features:

| Learning rate | Steps | Cost |
|---|---|---|
| 0.1 | 100 | 3.73 |
| 0.3 | 100 | 1.46 |
| 0.3 | 1,000 | 1.10 |

Other ways of scaling also work. You can divide by the maximum, or subtract the mean and divide by the range. The exact range is not
important. Ranges such as −3 to 3 or 0 to 1 are fine. Ranges such as −100 to 100 or −0.001 to 0.001 are not. Neither are values from 98
to 105: they are all far from 0.

## Two mistakes that cost days

**1. New data need the old numbers.** A new flat has 90 m² and 3 rooms. Scale it with the μ and σ of the **training set**, and the model
predicts 184.8. Forget the scaling, and it predicts 3284.8. There is no error message. So save μ and σ together with the weights.

**2. Compute μ and σ on the training set only.** If you use all the data, information about the test set leaks into the model. The test
then looks better than it should.

A column in which all values are equal has σ = 0. It carries no information, and the division fails. Remove it, or divide by 1.

## Which models need it?

| Needs scaling | Does not need it |
|---|---|
| everything trained with gradient descent, also neural networks | decision trees and forests |
| models with distances, such as nearest neighbours | linear regression with the exact solution |
| models with a penalty on the weights (lesson 4) | |

## Read the cost curve

Plot the cost over the steps. This **learning curve of the training** is your first tool when something is wrong:

| The curve | What it means | What to do |
|---|---|---|
| falls fast, then becomes flat | it works | stop when it is flat |
| falls very slowly | rate too small, or features not scaled | scale first, then raise the rate |
| goes up and down, or grows | rate too large | divide the rate by 3 or 10 |
| always grows, even with a tiny rate | a bug, such as + in place of − | check the gradient |

With a small enough rate, the cost must fall at **every** step, as long as each step uses all the data. If it does not, look for a bug.

To find a rate, try values that grow by a factor of about 3: 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1. Use few steps for each. Take the largest
one whose curve still falls smoothly.

## "Converged" can be a trap

An automatic test says: stop when the cost falls by less than ε = 0.001 in one step. Look at what it does here:

- Scaled features, rate 0.1: it stops after 430 steps with a cost of 1.20. That is close to the best, 1.10.
- Unscaled features, rate 0.0002: it stops after **11 steps** with a cost of 17.35. The valley floor is so flat that each step gains almost
  nothing.

A flat curve means "I am no longer moving". It does not mean "I am at the bottom". So look at the curve, and compare the result with a
baseline.

## Make better features

A linear model can only add its features. You can give it a product, a square or a ratio as a **new** feature. This is **feature
engineering**.

Example: land is sold by area, but your table has the width and the depth. No weights for width and depth can make a product. Add the
column area = width · depth, and the problem becomes easy for the model.

Squares and products have very different ranges: if x goes to 100, then x² goes to 10,000. So scale **after** you add them.

## A note on the slides

On C1_W2.pdf p. 17, the size in the right-hand formula is written as "2000k". It must be 2000. The result, 500 thousand dollars, is
right.

## Summary

- Different ranges make a narrow valley. Scale each feature: subtract the mean, divide by the standard deviation.
- Take μ and σ from the training set, save them, and use them for all new data.
- Look at the cost curve. Scale first, then choose the learning rate.
- A flat curve does not prove that you reached the minimum.
