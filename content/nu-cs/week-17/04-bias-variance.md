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
variance 0.25). Draw 300 training sets of 20 points each. Fit a polynomial of degree 1, 3, 5 and 7 to each set. Then measure, at 50
fixed test inputs:

| degree | bias² | variance | noise | bias² + variance + noise | mean test MSE | mean train MSE |
|--:|--:|--:|--:|--:|--:|--:|
| 1 (straight line) | 0.470 | 0.129 | 0.25 | 0.848 | 0.835 | 0.854 |
| 3 | 0.001 | 0.055 | 0.25 | **0.306** | **0.304** | 0.205 |
| 5 | 0.008 | 1.574 | 0.25 | 1.832 | 1.459 | 0.176 |
| 7 | 0.007 | 1.577 | 0.25 | 1.834 | 1.360 | 0.152 |

Read it column by column:

- **Bias²** collapses once the model can bend: from 0.470 for a line to almost zero for degree 3 and above.
- **Variance** is lowest at degree 3, then explodes. Degrees 5 and 7 occasionally produce a wild curve near the edges of a
  training set, and those few wild fits dominate the average.
- The sum of the three parts matches the measured test error closely (0.306 vs 0.304 at degree 3). The decomposition is not a
  metaphor; it is arithmetic.
- **Training error** falls steadily with degree, from 0.854 to 0.152. It cannot tell you where the sweet spot is. Test error can:
  degree 3 is best, and it is close to the noise floor of 0.25.

Degree 3 is the sweet spot here because the arc is smooth. With a different truth, the sweet spot would be elsewhere. That is why it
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
- Thinking "high variance" means noisy data. It is a property of the model and training-set size.
- Believing more data fixes bias. More data lowers variance; a straight line still misses the arc with a million points.
