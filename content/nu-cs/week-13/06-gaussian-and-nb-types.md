---
id: w13-06-gaussian-and-nb-types
title: "Gaussian, multinomial and Bernoulli Naive Bayes: matching the model to the features"
week: 13
order: 6
minutes: 40
objectives:
  - fit Gaussian Naive Bayes and reproduce one of its predictions from per-class means and variances
  - explain why Gaussian NB draws curved (quadratic) boundaries while logistic regression draws straight ones
  - choose among Gaussian, multinomial and Bernoulli Naive Bayes for a given feature type
  - compare Naive Bayes with logistic regression and know when each is the better first choice
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/Naive_Bayes_In_Depth.ipynb (Bayesian classification, Gaussian naive Bayes, multinomial naive Bayes, when to use naive Bayes)"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/Naive Bayes Classifier (new).pdf (types of Naive Bayes classifiers)"}
verified: false
---
# Gaussian, multinomial and Bernoulli Naive Bayes: matching the model to the features

The spam filter modelled word **counts**. Many datasets have continuous measurements instead, like Iris's petal lengths. The
course's "Naive Bayes in Depth" notebook shows the continuous version, **Gaussian Naive Bayes**. The slides list the main types.
This lesson works through Gaussian NB by hand, then maps each type to the data it suits.

## Gaussian Naive Bayes

The assumption: within each class, every feature follows its own normal (Gaussian) distribution, independently of the other
features. Training is just computing, per class and per feature, a **mean** and a **variance**. The notebook calls it "perhaps the easiest
naive Bayes classifier to understand".

For Iris, `GaussianNB().fit(X, y)` learns, for setosa:

| | sepal length | sepal width | petal length | petal width |
|---|---|---|---|---|
| mean (`theta_`) | 5.006 | 3.428 | 1.462 | 0.246 |
| variance (`var_`) | 0.122 | 0.141 | 0.030 | 0.011 |

The priors are 1/3 each, because the classes are balanced.

To classify a new flower x, the model sums log densities:

```
score(class) = ln P(class) + Σⱼ ln N(xⱼ ; meanⱼ, varianceⱼ)
```

For x = (6.0, 3.0, 4.8, 1.8) the three scores are about −302.9 (setosa), −4.43 (versicolor) and −3.00 (virginica). Setosa is
hopeless: a petal 4.8 cm long is about 19 standard deviations from setosa's mean. Turning the other two into probabilities gives
versicolor 0.19 and virginica 0.81, exactly `predict_proba`'s output. The prediction is virginica.

## Curved boundaries

Each class has its own variances. So the boundary where two class scores are equal is a **quadratic** curve, not a line. The
notebook's two-blob example shows such a slightly curved boundary. Logistic regression, by contrast, always draws a straight
boundary (week 11). Neither shape is always better.

## The independence assumption on Iris

Petal length and petal width correlate at 0.963 across the dataset. But the naive assumption is about correlation **within each
class**, and much of the 0.963 only reflects that the species differ in size. Within one species the correlation is smaller, but not
zero: 0.79 for the petal pair in versicolor, and 0.86 for sepal and petal length in virginica. Gaussian NB ignores this, so it partly
counts the same "big flower" evidence twice. With 5-fold cross-validation, Gaussian NB scores 95.3% on Iris against 97.3% for
logistic regression. The gap is in the direction you would expect, but it is only 3 flowers of 150, so do not read much into it.

## The types

The slides list the common variants; scikit-learn has one class for each.

| Type | Feature distribution assumed | Typical data | scikit-learn |
|---|---|---|---|
| Gaussian | Normal per feature and class | Continuous measurements | `GaussianNB` |
| Multinomial | Counts over a vocabulary | Word counts, TF-IDF | `MultinomialNB(alpha=…)` |
| Bernoulli | Present / absent (0/1) | Binary word occurrence, yes/no features | `BernoulliNB(alpha=…)` |

Bernoulli NB differs from multinomial in one useful way: it also counts the **absence** of a word as evidence. That helps for short
texts, where "this message does not contain 'meeting'" says something. scikit-learn also offers `ComplementNB`, a multinomial variant
that often works better on imbalanced text classes, and `CategoricalNB` for categorical features.

Match the model to the features. `MultinomialNB` on negative numbers raises an error, and `GaussianNB` rejects a sparse matrix. If you
convert the word counts with `.toarray()`, it fits a normal curve to data that is mostly zeros.

## Naive Bayes or logistic regression?

The notebook's "when to use" section and the slides agree on the strengths. In practice:

| Situation | Better first choice |
|---|---|
| Very little training data | Naive Bayes: few parameters, learns from counts |
| Huge vocabularies, need speed | Naive Bayes: one pass of counting, tiny model |
| Plenty of data, correlated features | Logistic regression: does not assume independence |
| Calibrated probabilities needed | Logistic regression (NB is overconfident) |
| A quick baseline for any text task | Naive Bayes |

The two are related. Multinomial NB is also a linear classifier in log space: its log-score is a weighted sum of word counts. The
difference is how the weights are found. NB **counts** (a generative model of how each class produces data). Logistic regression
**optimises** the weights to separate the classes directly (a discriminative model). With enough data, discriminative models usually
win. With little data, the generative model's strong assumptions often help.

Next week the course moves on to support vector machines. Naive Bayes stays useful as the fast, simple baseline to beat.
