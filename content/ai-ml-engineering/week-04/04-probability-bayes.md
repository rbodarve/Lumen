---
id: w04-04-probability-bayes
title: "Probability and Bayes' rule"
week: 4
order: 4
minutes: 50
objectives:
  - use the sum and product rules, and test two events for independence
  - compute a conditional probability from a table of counts
  - apply Bayes' rule and explain why a positive test can still mean "probably not"
  - check a probability calculation by simulation with NumPy
  - see how an LLM is a machine for conditional probabilities
sources:
  - {id: mml-book, scope: "6.1 Construction of a Probability Space", page: 178}
  - {id: mml-book, scope: "6.3 Sum Rule, Product Rule, and Bayes' Theorem", page: 189}
  - {id: yt-statquest-statistics, scope: "Video 21: Bayes' theorem (transcript statquest-stats-21)"}
  - {id: web-seeing-theory, scope: "Chapters 1 (Basic Probability) and 2 (Compound Probability); interactive, online only"}
verified: true
---
# Probability and Bayes' rule

Machine learning is full of uncertainty: noisy labels, unseen data, and models that output *how likely*
each answer is. A classifier outputs $P(\text{spam} \mid \text{email})$; a language model outputs
$P(\text{next token} \mid \text{text so far})$. This lesson gives you the three rules that everything
else is built from.

## The basics

A **probability** is a number between 0 and 1 attached to an **event** (a set of possible outcomes).
The probabilities of all outcomes add up to 1. For a fair die, $P(\text{even}) = 3/6 = 0.5$.

- **Complement:** $P(\text{not } A) = 1 - P(A)$.
- **Joint:** $P(A, B)$ is the probability that both happen.
- **Conditional:** $P(A \mid B)$, "A given B", is the probability of A once you know B happened:

$$P(A \mid B) = \frac{P(A, B)}{P(B)}$$

Knowing B shrinks the world to the cases where B happened; you then ask what fraction of those are also A.

## Working from a table of counts

Suppose 1,000 emails were labelled:

| | contains "free" | no "free" | total |
|---|---|---|---|
| spam | 120 | 80 | 200 |
| not spam | 40 | 760 | 800 |
| total | 160 | 840 | 1000 |

- $P(\text{spam}) = 200/1000 = 0.2$ (a **marginal**: read from the row total)
- $P(\text{spam}, \text{free}) = 120/1000 = 0.12$ (a **joint**: one cell)
- $P(\text{free} \mid \text{spam}) = 120/200 = 0.6$ (restrict to the spam row)
- $P(\text{spam} \mid \text{free}) = 120/160 = 0.75$ (restrict to the "free" column)

Note that $P(\text{free} \mid \text{spam}) \ne P(\text{spam} \mid \text{free})$. Confusing the two is the most
common probability mistake, and Bayes' rule is the tool for converting one into the other.

In NumPy, a table like this is a 2-D array; conditionals are divisions by row or column sums:

```python
import numpy as np
counts = np.array([[120, 80],      # rows: spam, not spam
                   [40, 760]])     # cols: free, no free
joint = counts / counts.sum()
p_spam_given_free = joint[0, 0] / joint[:, 0].sum()     # 0.75
```

## The two rules

**Product rule:** $P(A, B) = P(A \mid B)\,P(B)$ (just the conditional definition rearranged).

**Sum rule (law of total probability):** add up the joint over every case of the other variable:

$$P(A) = P(A \mid B)P(B) + P(A \mid \text{not } B)P(\text{not } B)$$

**Independence:** A and B are independent when knowing one tells you nothing about the other:
$P(A \mid B) = P(A)$, equivalently $P(A, B) = P(A)P(B)$. In the table, $P(\text{free}) = 0.16$ but
$P(\text{free} \mid \text{spam}) = 0.6$, so "free" and spam are clearly not independent (which is what makes the
word a useful feature).

## Bayes' rule

Write the product rule both ways, $P(A \mid B)P(B) = P(B \mid A)P(A)$, and divide:

$$P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}$$

The parts have names: $P(A)$ is the **prior** (belief before evidence), $P(B \mid A)$ the **likelihood**
(how well A explains the evidence), $P(B)$ the **evidence** (usually computed with the sum rule), and
$P(A \mid B)$ the **posterior** (updated belief).

### The classic example: a medical test

A disease affects 1% of people. A test catches 90% of true cases (**sensitivity**) but also flags 5% of
healthy people (**false positive rate**). You test positive. What's the chance you're ill?

$$P(+) = 0.90 \times 0.01 + 0.05 \times 0.99 = 0.009 + 0.0495 = 0.0585$$

$$P(\text{ill} \mid +) = \frac{0.90 \times 0.01}{0.0585} \approx 0.154$$

Only about **15%**. The test is decent, but healthy people outnumber ill ones 99 to 1, so their 5% false
alarms swamp the true positives. Picture 1,000 people: 10 are ill (9 test positive), 990 are healthy
(about 50 test positive); of about 59 positives, only 9 are ill.

Evidence accumulates: if a second test is also positive, use 0.154 as the new prior and apply the rule again.
The posterior jumps to about 0.77. This assumes the two tests are **independent given the illness**: for a person whose
health you know, one result tells you nothing about the other.

This "rare event" effect matters in AI engineering too: a guardrail that flags 5% of harmless prompts
will mostly produce false alarms if real attacks are 1 in 1,000 prompts.

## Checking by simulation

When unsure of a calculation, simulate it. Random draws from NumPy make it a few lines:

```python
rng = np.random.default_rng(0)
n = 1_000_000
ill = rng.random(n) < 0.01
positive = np.where(ill, rng.random(n) < 0.90, rng.random(n) < 0.05)
ill[positive].mean()          # ≈ 0.154
```

`ill[positive]` keeps only the positive cases (boolean indexing, week 3), and the mean of a boolean
array is the fraction of `True`.

## Where this shows up in AI engineering

- **Classifiers** output a posterior-like probability; a threshold turns it into a decision.
- **Naive Bayes** spam filters apply Bayes' rule assuming the words are independent given the class.
- **Language models** estimate $P(\text{token} \mid \text{context})$; generating text is repeatedly sampling
  from that conditional distribution. By the product rule, the probability of a whole sentence is the
  product of these per-token conditionals (which is why log-probabilities, which add, are used instead).

## Summary

- $P(A \mid B) = P(A, B)/P(B)$: restrict to the cases where B happened.
- Product rule $P(A,B) = P(A\mid B)P(B)$; sum rule adds joints over cases; independence means $P(A,B) = P(A)P(B)$.
- Bayes: posterior = likelihood × prior / evidence. With a rare condition, most positives are false.
- $P(A \mid B) \ne P(B \mid A)$ in general.
- Simulate with NumPy to check your algebra.

**Read next:** MML sections 6.1 and 6.3; the StatQuest Bayes' theorem video (transcript in the library);
optionally, the Seeing Theory chapters (online).
