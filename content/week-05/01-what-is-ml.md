---
id: w05-01-what-is-ml
title: "What machine learning is, and when not to use it"
week: 5
order: 1
minutes: 45
objectives:
  - explain machine learning as learning a function from examples
  - tell supervised (classification, regression) from unsupervised learning
  - name features, labels, training and prediction in a concrete problem
  - build a non-ML baseline first, and say why it matters
  - decide whether a problem is worth solving with ML at all
sources:
  - {id: python-data-science-handbook, scope: "Notebook 5.01: What Is Machine Learning? (supervised vs unsupervised, the four example tasks)"}
  - {id: fsdl-l1-when-to-use-ml, scope: "Section 2: when to use ML at all; picking high-impact, low-cost problems"}
  - {id: eyan-first-rule-of-ml, scope: "Whole post: start with heuristics and a look at the data"}
verified: false
---
# What machine learning is, and when not to use it

Weeks 1-4 gave you Python, NumPy and the math. This week you put them together into **machine
learning**: programs whose behaviour comes from data rather than hand-written rules. Even though the
course is about LLM applications, these fundamentals (splits, overfitting, metrics, baselines) are exactly
what you'll use to evaluate LLM systems in weeks 11-12.

## Learning a function from examples

Ordinary programming: you write the rules, the computer applies them to inputs.

Machine learning: you give the computer **examples of inputs with the answers**, and an algorithm finds
a function that maps one to the other. Then you apply that function to new inputs.

$$\text{examples } (x_i, y_i) \;\xrightarrow{\text{training}}\; \text{model } f \;\xrightarrow{\text{prediction}}\; f(x_\text{new}) \approx y_\text{new}$$

You've already done this: in week 4 you fitted $\hat{y} = wx + b$ to data by gradient descent. That *was*
machine learning. The rest is scaling the idea up and, above all, checking honestly that the learned function
works on data it hasn't seen.

## Vocabulary

Suppose you want to predict whether a support ticket is urgent.

| Term | Meaning | In the example |
|---|---|---|
| **example / sample** | one row of data | one ticket |
| **features** ($X$) | the inputs the model sees | length, words used, customer tier, hour sent |
| **label / target** ($y$) | the answer to predict | urgent or not |
| **model** | the learned function | e.g. logistic regression |
| **training** | fitting the model's parameters to labelled examples | `model.fit(X, y)` |
| **inference / prediction** | applying the model to new inputs | `model.predict(X_new)` |

By convention `X` is a 2-D array or DataFrame of shape `(n_samples, n_features)` (capital letter,
because it's a matrix) and `y` a 1-D array of length `n_samples`.

## Kinds of learning

**Supervised learning** has labels.

- **Classification**: the label is a category (spam/not spam, which of 10 digits, positive/neutral/negative).
- **Regression**: the label is a number (a price, a delivery time, a temperature).

**Unsupervised learning** has no labels; it finds structure in $X$ alone.

- **Clustering**: group similar examples (customer segments, similar documents).
- **Dimensionality reduction**: compress features while keeping what matters (PCA, from week 4).

LLMs fit this picture too. Pre-training is "self-supervised": the label is simply the next token of the
text, so labels come free with any text. Fine-tuning on question/answer pairs is ordinary supervised
learning, and embedding models (week 8) power clustering and search.

## The first rule: start without machine learning

Before training anything, build the **simplest thing that could work** and measure it:

- a rule: "urgent if it contains *outage*, *down* or *refund*, or the customer is on the enterprise tier"
- a statistic: "always predict the most common class", or "predict the average price for the neighbourhood"

This **baseline** does three jobs. It forces you to look at the data and understand the problem. It gives
a number that any model must beat to be worth its cost (you'd be surprised how often a model barely
beats "always predict the majority class"). And sometimes it's simply good enough to ship.

```python
import numpy as np
y_train = np.array([0, 0, 1, 0, 0, 0, 1, 0, 0, 0])      # 1 = urgent
majority = np.bincount(y_train).argmax()                  # 0
baseline_accuracy = (y_train == majority).mean()          # 0.8
```

80% accuracy from a model that knows nothing. Any real model has to be judged against that number, which
is why accuracy alone can mislead (lesson 5).

## Is ML worth it here?

Machine learning projects are expensive: you need data, labels, evaluation and ongoing monitoring, and
they fail more often than ordinary software projects. Ask:

1. **Is there a simpler way?** Rules, a lookup table, a SQL query, a statistic?
2. **Is the value high?** Where would cheaper or better predictions change a decision that matters?
3. **Is the cost low enough?** Is data available? How harmful is a wrong prediction? (The stricter the
   accuracy requirement, the faster cost rises.)
4. **Is it feasible?** Is the pattern learnable from the available features, and has anyone solved something similar?

In 2026 there's a new option at step 1: prompt an existing LLM. For many text tasks (classify a ticket,
extract fields from an email) a well-prompted model is a strong baseline you can build in an afternoon.
It still needs the same discipline: labelled examples to measure it on, a baseline to beat, and a check
that it works on data it hasn't seen. That's what the rest of this week teaches.

## Summary

- ML learns a function from example inputs and answers, then applies it to new inputs.
- Features $X$ (n_samples × n_features), label $y$; training = fit, inference = predict.
- Supervised: classification (categories) and regression (numbers). Unsupervised: clustering, dimensionality reduction.
- Always build a non-ML baseline first; a model must beat it to earn its cost.
- Use ML only where the value is high, the cost is acceptable and simpler methods fall short. Prompting an LLM is now a strong baseline for text tasks.

**Read next:** PDSH notebook 5.01; FSDL lecture 1 notes, section 2; Eugene Yan's "The First Rule of Machine Learning".
