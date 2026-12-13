---
id: w03-09-distributions-covariance
title: "Distributions, variance and correlation"
week: 3
order: 9
minutes: 50
objectives:
  - describe a random variable by its distribution
  - compute the mean and the variance of a distribution
  - use the binomial and the normal distribution
  - compute covariance and correlation, and say what they cannot show
sources:
  - {id: mml-book, scope: "6.2 Discrete and Continuous Probabilities", page: 184}
  - {id: mml-book, scope: "6.4.1-6.4.5 Means, covariances, independence", page: 193}
  - {id: mml-book, scope: "6.5 Gaussian Distribution", page: 203}
verified: false
---
# Distributions, variance and correlation

The last lesson gave a probability to one event. Now the result is a number: how many requests fail, or how long an answer takes. A
number that depends on chance is a **random variable**. Its **distribution** says how the probability is spread over the values.

## Counting successes: the binomial distribution

A model fails on each request with probability 0.3. You send 3 independent requests. Let $X$ be the number of failures.

$X = 1$ can happen in 3 ways: the failure is first, second or third. Each way has the probability 0.3 · 0.7 · 0.7 = 0.147. So
P(X = 1) = 3 · 0.147 = 0.441. In general:

$$P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}$$

The first factor counts the ways. In Python it is `math.comb(n, k)`.

| k | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| P(X = k) | 0.343 | 0.441 | 0.189 | 0.027 |

The probabilities add up to 1. That is true for every distribution, and it is a good test for your code.

## Mean and variance

The **expected value**, or mean, weighs every value with its probability:

$$E[X] = 0 \cdot 0.343 + 1 \cdot 0.441 + 2 \cdot 0.189 + 3 \cdot 0.027 = 0.9$$

You never see 0.9 failures. It is the average over many repetitions.

The **variance** is the expected squared distance from the mean. The **standard deviation** is its square root, and it has the same
unit as the values. For the binomial distribution there are short formulas: the mean is $np$, and the variance is $np(1-p)$. Here they
give 0.9 and 0.63.

## Continuous values: areas, not heights

An answer time can be 812.4 ms or 812.41 ms. The probability of one exact value is 0. So a continuous variable has a **density**, and
the probability of a range is the **area** under the density.

A density may be larger than 1. Take a value that is spread evenly from 0 to 0.5. The area must be 1, so the height is 2. The height
is not a probability.

## The normal distribution

The **normal** (Gaussian) distribution is the bell curve. It has two parameters: the mean μ and the standard deviation σ. Three
numbers are worth remembering:

| Range | Share of the values |
|---|---|
| μ ± 1σ | 68.3% |
| μ ± 2σ | 95.4% |
| μ ± 3σ | 99.7% |

The **z-score** says how many standard deviations a value is from the mean: $z = (x - \mu)/\sigma$. If answer times are normal with
mean 800 ms and standard deviation 100 ms, then 1000 ms has z = 2. About 2.3% of the answers are slower.

```python
from statistics import NormalDist

print(1 - NormalDist(800, 100).cdf(1000))   # about 0.0228
```

**Check the "if".** Real answer times have a long tail on the right: a few are very slow. For such data the normal distribution
promises far too few slow answers. Draw a histogram first, and report the median and a high percentile.

## Two variables: covariance and correlation

Do two quantities grow together? Take four customers, with months as a customer $x$ and orders $y$:

| x | y | x − mean | y − mean | Product |
|---|---|---|---|---|
| 1 | 2 | −1.5 | −3 | 4.5 |
| 2 | 4 | −0.5 | −1 | 0.5 |
| 3 | 5 | 0.5 | 0 | 0 |
| 4 | 9 | 1.5 | 4 | 6 |

The **covariance** is the mean of the products: 11 / 4 = 2.75. It is positive, because both values are usually on the same side of their
means.

Covariance depends on the units. Count the orders in thousandths, and it becomes 2750. So divide by both standard deviations. The
result is the **correlation**, always from −1 to 1:

$$\text{corr}(x, y) = \frac{2.75}{\sqrt{1.25} \cdot \sqrt{6.5}} \approx 0.965$$

In the geometry of lesson 2, the correlation is the cosine similarity of the two centred columns. The **covariance matrix** holds the
variances on the diagonal and the covariances next to it. PCA in lesson 4 takes its eigenvectors.

## What correlation cannot show

**Correlation 0 does not mean independent.** Let $x$ be −1, 0 or 1 with equal probability, and $y = x^2$. Then $y$ depends completely
on $x$, but the covariance is 0. Correlation sees only straight-line relations.

**Correlation is not a cause.** Ice cream sales and drownings grow together, because both grow in hot weather.

## Adding random variables

Means always add: $E[X + Y] = E[X] + E[Y]$. Variances need one more term:

$$\text{Var}(X + Y) = \text{Var}(X) + \text{Var}(Y) + 2\,\text{Cov}(X, Y)$$

For the table: 1.25 + 6.5 + 2 · 2.75 = 13.25. If the variables are independent, the covariance is 0 and the variances simply add. The
next lesson needs exactly this case, to find out how reliable an average is.

## Summary

- A distribution spreads a total probability of 1 over the values. For continuous values, areas are probabilities.
- Binomial: the number of successes in n independent trials, with mean np and variance np(1 − p).
- Normal: 68%, 95% and 99.7% within 1, 2 and 3 standard deviations. Check the shape of your data first.
- Correlation is covariance without units. It shows straight-line relations only, and no causes.
