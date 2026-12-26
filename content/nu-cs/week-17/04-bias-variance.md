---
id: w17-04-bias-variance
title: "Bias and variance: the straight line, the squiggly line and the sweet spot"
week: 17
order: 4
minutes: 40
objectives:
  - define bias and variance in the deck's words and in the formal sense
  - explain why the most flexible model wins on training data and can lose on test data
  - measure bias², variance and noise by simulation and check that they add up to the test error
  - place underfitting, overfitting and the sweet spot on a model-complexity scale
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Bias and Variance.pdf (true relationship curve, simple models, complex models, variance, overfitting, finding the sweet spot)"}
verified: false
---
# Bias and variance: the straight line, the squiggly line and the sweet spot

Weeks 15 and 16 kept saying "trees have high variance" and "forests reduce variance". The course's "Bias and Variance" deck defines
the two words with a jeepney example. This lesson follows the deck, then makes the ideas precise with a simulation you can run.

## The deck's story

The deck plots jeepney fare against fuel price. The **true relationship** is an arc: fares rise with fuel price, then level off. The
data is split into a training set and a test set.

- A **straight line** (linear regression) cannot bend. However well it is fitted, it never follows the arc. The deck calls this
  inability to capture the true relationship **bias**. The straight line has a relatively large bias.
- A **squiggly line** (a very flexible model) bends through every training point. Its training sum of squares is zero. Its bias is
  very small.
- On the **test** set the result reverses: the straight line fits better. The squiggly line followed the noise in the training
  points, and the noise does not repeat.

The deck calls the difference in fit between training and test data **variance**. The squiggly line has high variance: it might
predict well on one dataset and terribly on the next. The straight line has low variance: its predictions are only good, not great,
but **consistently** good. A model that fits the training set very well but the test set badly is **overfit**.

You can check the deck's claim with its own 13 points (7 for training, 6 for testing). Fit a line and a degree-6 polynomial, which has
enough freedom to pass through all 7 training points:

| model | training sum of squares | test sum of squares |
|:--|--:|--:|
| straight line | 4.81 | 4.82 |
| degree-6 polynomial | 0.00 | 466 |

The line is equally mediocre on both sets. The flexible curve is perfect on one and useless on the other.

The goal is low bias and low variance at once: the **sweet spot** between a simple and a complex model.

## The formal definitions

The deck's "difference between training and test fit" is a useful symptom. The textbook definitions look at what happens when you
repeat the whole experiment with **new training sets** from the same source. Fix one input x and train many models, each on its own
training set:

- **Bias** is how far the *average* prediction is from the truth at x. It measures systematic error.
- **Variance** is how much the predictions *spread* around their own average. It measures sensitivity to the training set.
- **Noise** is the irreducible scatter of the data around the truth. No model can remove it.

For squared error these three add up exactly:

  expected test error = bias² + variance + noise.

## A simulation

Take an arc as the truth, f(x) = 2 + 3·sin(x/2) for x between 0 and 6, and add noise with standard deviation 0.5 (noise
variance 0.25). Draw 1 000 training sets. Each has 20 points at the same evenly spaced inputs, with new noise. Fit polynomials of
several degrees to each set. Then measure at 50 test inputs between 0.5 and 5.5:

| degree | bias² | variance | noise | bias² + variance + noise | mean test MSE | mean train MSE |
|--:|--:|--:|--:|--:|--:|--:|
| 1 (straight line) | 0.536 | 0.021 | 0.25 | 0.806 | 0.812 | 1.074 |
| 2 | 0.003 | 0.028 | 0.25 | **0.281** | **0.280** | 0.214 |
| 3 | 0.002 | 0.037 | 0.25 | 0.289 | 0.288 | 0.201 |
| 5 | 0.000 | 0.059 | 0.25 | 0.309 | 0.307 | 0.172 |
| 7 | 0.000 | 0.078 | 0.25 | 0.328 | 0.329 | 0.147 |
| 12 | 0.000 | 0.138 | 0.25 | 0.388 | 0.388 | 0.087 |

Read it column by column:

- **Bias²** collapses once the model can bend: from 0.536 for a line to almost zero for degree 2 and above.
- **Variance** is lowest for the line and grows with every extra degree, from 0.021 to 0.138.
- The sum of the three parts matches the measured test error in every row (0.281 vs 0.280 at degree 2). The decomposition is not a
  metaphor; it is arithmetic.
- **Training error** falls steadily with degree, from 1.074 to 0.087. It cannot tell you where the sweet spot is. Test error can:
  degree 2 is best, and it is close to the noise floor of 0.25.

Exercise 2 draws the inputs at random as well. Then some training sets leave a gap near an edge, and a flexible polynomial swings wildly
across it. A few such fits push the average variance of degree 7 from 0.08 to between 3 and 14, depending on the seed. The line
(about 0.11) and degree 2 (about 0.04) stay low. High variance often looks like this: usually fine, sometimes terrible.

Degree 2 is the sweet spot here because this arc is almost a parabola. With a different truth, the sweet spot would be elsewhere. That is why it
is found by validation (lessons 5 and 6), not by rule.

## Bias, variance and the models of this unit

| model | bias | variance | lever that moves it |
|:--|:--|:--|:--|
| linear / logistic regression | high if the truth bends | low | add features; lower regularisation |
| KNN | low for small k | high for small k | larger k lowers variance |
| deep decision tree | low | high | depth limits, pruning (week 16) |
| random forest | low (like its trees) | lower than one tree | more, less correlated trees |
| SVM with RBF kernel | depends on C and γ | high for large C and γ | smaller C or γ |

Forests are the cleanest example of the trade-off being broken rather than traded: averaging keeps the trees' low bias and removes much
of their variance.

## Common mistakes

- Judging a model by its training error. The most flexible model always wins there.
- Thinking "high variance" means noisy data. It is the model's sensitivity to its training set. Noise is a separate term,
  although noisier data also raises variance.
- Believing more data fixes bias. More data lowers variance; a straight line still misses the arc with a million points.
