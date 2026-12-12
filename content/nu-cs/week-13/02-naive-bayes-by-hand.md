---
id: w13-02-naive-bayes-by-hand
title: "Naive Bayes by hand: the slides' spam filter, the naive assumption and Laplace smoothing"
week: 13
order: 2
minutes: 45
objectives:
  - estimate word probabilities per class from counts and a prior from class frequencies
  - score a message for each class and pick the larger
  - explain what is "naive" about the model and why it still works
  - fix the zero-frequency problem with Laplace (add-α) smoothing and avoid underflow with logs
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/Naive Bayes Classifier (new).pdf (spam filter demo, why naive, advantages and disadvantages, appendices)"}
verified: false
---
# Naive Bayes by hand: the slides' spam filter, the naive assumption and Laplace smoothing

The course's Naive Bayes slides build a spam filter with a pencil. There are 12 emails, a four-word vocabulary, and one new message
to classify. This lesson redoes their arithmetic, then pushes the example until it breaks and repairs it.

## Training: counting words

Of the 12 training emails, 8 are normal and 4 are spam. Count every word in each group:

| Word | Count in normal | P(word \| normal) | Count in spam | P(word \| spam) |
|---|---|---|---|---|
| Dear | 8 | 8/17 = 0.47 | 2 | 2/7 = 0.29 |
| Friend | 5 | 5/17 = 0.29 | 1 | 1/7 = 0.14 |
| Lunch | 3 | 3/17 = 0.18 | 0 | 0/7 = 0 |
| Money | 1 | 1/17 = 0.06 | 4 | 4/7 = 0.57 |
| **Total** | **17** | | **7** | |

Each probability is a word's count divided by the total number of words in that class. The **priors** come from the email counts:
P(normal) = 8/12 = 0.67 and P(spam) = 4/12 = 0.33.

## Classifying "Dear Friend"

Multiply the prior by the probability of each word in the message:

```
normal: 0.67 × 0.47 × 0.29 ≈ 0.09
spam:   0.33 × 0.29 × 0.14 ≈ 0.01
```

0.09 > 0.01, so "Dear Friend" is classified as normal. These scores are `P(class) · P(words | class)`: Bayes' numerator from lesson
1. Divide each by their sum, and you get posteriors: P(normal | "Dear Friend") ≈ 0.87.

## What is naive

To get P("Dear Friend" | normal), the model simply multiplies P(Dear | normal) by P(Friend | normal). That is correct only if the
words are **independent within each class**. Real language is not like that: "Dear" makes "Friend" more likely.

The slides point out the visible symptom: the score for "Dear Friend" equals the score for "Friend Dear". The model ignores word
order, grammar and context entirely. This is called a **bag of words**.

It still works surprisingly well for spam filtering. Classification needs only the *ranking* of the class scores to be right, not
the probabilities themselves. The independence errors distort the probabilities, often pushing them to extremes, but the ranking
usually survives.

## Breaking it: the zero-frequency problem

Now classify "Lunch Money Money Money". It is clearly spam-like, because "Money" appears three times.

```
normal: 0.67 × 0.18 × 0.06 × 0.06 × 0.06 ≈ 0.000024
spam:   0.33 × 0     × 0.57 × 0.57 × 0.57 = 0
```

"Lunch" never appeared in the training spam, so P(Lunch | spam) = 0. One zero wipes out the whole product. The message is
classified normal, whatever the other words say. The slides list this as Naive Bayes' first disadvantage.

## Laplace smoothing

The fix, also named in the slides, is to add a small pseudo-count α to every word count. With vocabulary size V:

```
P(word | class) = (count + α) / (total words in class + α·V)
```

With α = 1 (Laplace smoothing) and V = 4:

| Word | Normal (count+1)/21 | Spam (count+1)/11 |
|---|---|---|
| Dear | 9/21 = 0.43 | 3/11 = 0.27 |
| Friend | 6/21 = 0.29 | 2/11 = 0.18 |
| Lunch | 4/21 = 0.19 | 1/11 = 0.09 |
| Money | 2/21 = 0.10 | 5/11 = 0.45 |

Now "Lunch Money Money Money" scores 0.00011 for normal and 0.0028 for spam. The posterior P(spam) is about 0.96. "Dear Friend" stays
normal (0.082 vs 0.017). In scikit-learn, α is the `alpha` parameter of `MultinomialNB`, default 1.0.

## Logs prevent underflow

A real email has hundreds of words. Multiplying hundreds of probabilities, each well below 1, underflows to exactly 0.0 in floating
point. Implementations add **log** probabilities instead:

```
score(class) = ln P(class) + Σ ln P(wordᵢ | class)
```

The class with the larger log-score wins, the same decision as before. scikit-learn stores these logs in `class_log_prior_` and
`feature_log_prob_`.

## The slides' pros and cons, in short

- **Pros:** simple to estimate (just counts); fast and memory-light; handles very many features, such as one per word.
- **Cons:** the zero-frequency problem (fixed by smoothing); the independence assumption is unrealistic, so its probabilities
  should not be trusted at face value.
