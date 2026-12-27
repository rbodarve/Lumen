---
id: w27-02-generative-versus-discriminative
title: "Generative versus discriminative models, likelihood and loss"
week: 27
order: 2
minutes: 50
objectives:
  - state which probability a generative and a discriminative classifier learn, and how a generative one still classifies
  - name what each kind can do that the other cannot (sampling, missing features, outlier scores; fewer assumptions)
  - correct two common overstatements about discriminative models
  - show that minimising log loss is maximising the likelihood, and that squared error matches a Gaussian likelihood
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/1 - Generative vs Discriminative Models/Generative vs Discriminatve Models_2024-12-02.pdf (generative models, discriminative models, examples, joint and conditional probability with a four-row table)"}
  - {id: nu-ccadmacl, scope: "Course Materials/1 - Generative vs Discriminative Models/Review on Machine Learning Concepts_2024-12-02.pdf (supervised learning, regression and classification, dataset, model, training, evaluation, inference, loss function, likelihood)"}
verified: false
---
# Generative versus discriminative models, likelihood and loss

The course opens its second half with two short decks. One reviews supervised learning: features, labels, training by reducing a loss, evaluation and inference. The other splits classifiers into two families. This lesson ties both together with the probabilities from lesson 01.

## Two ways to learn a classifier

Let x be the features and y the class.

- A **generative** model learns the **joint** distribution p(x, y), usually as p(y) · p(x | y): how common each class is, and what its examples look like. To classify, it applies Bayes' rule and picks the class with the largest p(y) · p(x | y).
- A **discriminative** model learns p(y | x) directly (logistic regression, a softmax network), or only a decision boundary with no probability at all (a support vector machine).

The deck's examples fit this split. Naive Bayes is generative. SVMs, neural network classifiers, k-nearest neighbours and decision trees are discriminative. Hidden Markov models and GANs are generative too.

"Generative" here means "models how x is produced", not "is used to create images". Nobody uses naive Bayes to draw pictures, but it is generative: from its p(y) and p(x | y) you *could* sample new rows.

## What each family buys you

A generative model knows p(x), so it can:

- **sample** new examples of a class;
- **handle a missing feature** by summing it out of p(x | y);
- **flag outliers**, because a row with a very low p(x) is unlike the training data.

A discriminative model spends all its capacity on the boundary. It does not need to model how the features are distributed, which is often hard. With enough data it usually reaches a lower error. A classic comparison of naive Bayes and logistic regression (Ng and Jordan, 2001) found the usual pattern: the generative model approaches its best error with fewer examples, and the discriminative model ends lower once data is plentiful.

## Two overstatements in the deck

The deck says discriminative models map inputs "to binary outputs". They handle any number of classes: softmax regression, trees and k-NN are all multi-class.

It also says they "don't make any assumptions about the data points". Every model assumes something. Logistic regression assumes that the log-odds are a linear function of x. k-NN assumes that nearby points share labels, under the distance you chose. A tree assumes that the boundary is made of axis-parallel splits. The true difference is narrower: a discriminative model makes **no assumption about p(x)**.

## The four-row example

The deck's table has four rows: (x, y) = (1, 0), (1, 0), (2, 0), (2, 1). A generative model estimates p(y = 0) = 3/4, p(x = 1 | y = 0) = 2/3, p(x = 2 | y = 0) = 1/3, and p(x = 2 | y = 1) = 1. A discriminative model estimates p(y | x) directly: p(y = 0 | x = 1) = 1 and p(y = 1 | x = 2) = 1/2.

Apply Bayes' rule to the generative numbers for x = 2:

$$p(y=1 \mid x=2) = \frac{\tfrac14 \cdot 1}{\tfrac34 \cdot \tfrac13 + \tfrac14 \cdot 1} = \frac{0.25}{0.5} = 0.5.$$

The two agree. With one discrete feature and counts, both models simply memorise the table. They differ once there are many features and the generative model makes a simplifying assumption, such as naive Bayes' "features are independent given the class".

## Likelihood and loss

The review deck says the model learns by reducing a loss, and then mentions likelihood. The two are one idea.

The **likelihood** of the parameters is the probability the model gives to the observed labels. For a classifier that outputs p̂ᵢ = p(yᵢ = 1 | xᵢ), it is ∏ᵢ p̂ᵢ^yᵢ (1 − p̂ᵢ)^(1−yᵢ). Products of many small numbers underflow, so we take logs and a minus sign. The **negative log-likelihood** divided by n is the **log loss** (binary cross-entropy):

$$\text{log loss} = -\frac{1}{n}\sum_i \big[y_i \log \hat p_i + (1 - y_i)\log(1 - \hat p_i)\big].$$

So minimising log loss *is* maximum likelihood. The same holds for regression: if you assume the targets have Gaussian noise around the prediction, the negative log-likelihood is the squared error divided by 2σ², plus a constant. For a fixed σ, minimising it is minimising the squared error. That is why mean squared error is the default regression loss.

```python
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression

gen = GaussianNB().fit(X_train, y_train)            # learns p(y) and p(x | y)
dis = LogisticRegression().fit(X_train, y_train)    # learns p(y | x)
gen.predict_proba(X_test); dis.predict_proba(X_test)
```

Both give probabilities. Score them with `sklearn.metrics.log_loss` on the **test** set. The review deck's last steps, evaluation and inference, only mean something on examples the model did not train on.
