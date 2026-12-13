---
id: w04-05-distributions-statistics
title: "Distributions and summary statistics"
week: 4
order: 5
minutes: 55
objectives:
  - describe a random variable by its distribution (PMF for discrete, PDF for continuous)
  - compute expected value and variance, from a formula and from samples
  - recognise the Bernoulli, binomial, uniform, normal and categorical distributions
  - explain the central limit theorem and the standard error
  - implement softmax with temperature and explain how it shapes an LLM's choices
sources:
  - {id: mml-book, scope: "6.2 Discrete and Continuous Probabilities", page: 184}
  - {id: mml-book, scope: "6.4 Summary Statistics and Independence", page: 192}
  - {id: mml-book, scope: "6.5 Gaussian Distribution", page: 203}
  - {id: yt-statquest-statistics, scope: "Videos 02 (distributions), 03 (normal distribution), 06 (mean, variance, SD), 22 (expected values), 25 (central limit theorem), 28 (SD vs SE)"}
verified: true
---
# Distributions and summary statistics

In week 3 you computed means and standard deviations of *data*. This lesson looks at the *process* that
generates data: a **random variable** and its **distribution**. The payoff for AI engineering comes at
the end: an LLM's output at each step is a probability distribution over tokens, and settings like
temperature reshape it.

## Random variables and distributions

A **random variable** $X$ is a number whose value comes from a random process: a die roll, a person's
height, the next token's ID.

- **Discrete** $X$ (countable values) has a **probability mass function (PMF)**: $P(X = x)$ for each value,
  summing to 1. A fair die: $P(X = k) = 1/6$ for $k = 1..6$.
- **Continuous** $X$ has a **probability density function (PDF)** $p(x)$. Densities aren't probabilities;
  areas under them are: $P(a \le X \le b) = \int_a^b p(x)\,dx$, and the total area is 1. For a continuous
  variable, $P(X = \text{exactly } 1.75)$ is 0.

## Expected value and variance

The **expected value** (mean) is the probability-weighted average of the values:

$$\mathbb{E}[X] = \sum_x x\,P(X = x) \qquad \text{(continuous: } \textstyle\int x\,p(x)\,dx\text{)}$$

The **variance** is the expected squared distance from the mean, and the **standard deviation** is its
square root:

$$\operatorname{Var}[X] = \mathbb{E}\big[(X - \mathbb{E}[X])^2\big]$$

For a fair die, $\mathbb{E}[X] = (1+2+\dots+6)/6 = 3.5$ and $\operatorname{Var}[X] = 35/12 \approx 2.92$.
You'll never roll 3.5; the expected value is the long-run average, not a likely outcome.

```python
import numpy as np
values = np.arange(1, 7)
probs = np.full(6, 1 / 6)
mean = values @ probs                        # 3.5
var = ((values - mean) ** 2) @ probs         # 2.9166...

rng = np.random.default_rng(0)
rolls = rng.integers(1, 7, size=100_000)
rolls.mean(), rolls.var()                    # ≈ 3.5, ≈ 2.92 (sample estimates)
```

`mean` and `var` are the *distribution's* exact values; `rolls.mean()` is a *sample* estimate that gets closer
as the sample grows. Two useful rules: $\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$, and
$\operatorname{Var}[aX + b] = a^2 \operatorname{Var}[X]$ (shifting doesn't change spread).

## A small zoo of distributions

| Distribution | Models | Parameters | Mean | Variance |
|---|---|---|---|---|
| Bernoulli | one yes/no trial (click or not) | $p$ | $p$ | $p(1-p)$ |
| Binomial | number of successes in $n$ trials | $n, p$ | $np$ | $np(1-p)$ |
| Uniform | any value in $[a, b]$ equally likely | $a, b$ | $(a+b)/2$ | $(b-a)^2/12$ |
| Normal (Gaussian) | sums of many small effects, noise | $\mu, \sigma$ | $\mu$ | $\sigma^2$ |
| Categorical | one of $K$ classes (next token!) | $p_1..p_K$ | n/a | n/a |

The **normal distribution** $\mathcal{N}(\mu, \sigma^2)$ has the bell-shaped density

$$p(x) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\!\left(-\frac{(x - \mu)^2}{2\sigma^2}\right)$$

About 68% of values fall within $1\sigma$ of the mean, 95% within $2\sigma$ and 99.7% within $3\sigma$.
Neural-network weights are usually initialised from a normal (or uniform) distribution, and the MSE loss
from lesson 2 is exactly what you get by assuming normally distributed noise.

NumPy draws from all of these: `rng.binomial(10, 0.5, size=1000)`, `rng.normal(0, 1, size=1000)`,
`rng.choice(K, p=probs)` for a categorical.

## The central limit theorem and the standard error

Average $n$ independent draws from *almost any* distribution (with finite variance). The **central
limit theorem (CLT)** says that as $n$ grows, the distribution of that average approaches a normal
distribution, centred on the true mean, with standard deviation

$$\text{SE} = \frac{\sigma}{\sqrt{n}}$$

That's the **standard error**: the uncertainty of a *mean*, as opposed to the standard deviation, which
is the spread of *individual values*. Quadrupling the sample halves the standard error.

Practical consequence for AI engineering: if you evaluate a model on 100 test questions and get 80%
right, the standard error is about $\sqrt{0.8 \times 0.2 / 100} = 0.04$, so another model scoring 83% on
the same 100 questions is *not* clearly better. Small eval sets give noisy scores; you'll meet this
again in the evaluation weeks.

## Softmax: turning scores into a categorical distribution

A classifier or LLM produces raw scores (**logits**) $z_1..z_K$, one per class or token. **Softmax**
turns them into a categorical distribution:

$$\operatorname{softmax}(\mathbf{z})_i = \frac{e^{z_i}}{\sum_j e^{z_j}}$$

Every output is positive and they sum to 1. For logits $[2, 1, 0]$: about $[0.665, 0.245, 0.090]$.

**Temperature** $T$ divides the logits first: $\operatorname{softmax}(\mathbf{z}/T)$.

- $T = 0.5$ sharpens it to about $[0.867, 0.117, 0.016]$: more predictable text.
- $T = 2$ flattens it to about $[0.506, 0.307, 0.186]$: more varied, riskier text.
- As $T \to 0$, all the mass goes to the top token (greedy decoding).

That's what the `temperature` setting in many LLM APIs does (some reasoning models don't let you change it). $T = 0$ would
divide by zero, so software treats it as a special case: take the top token. **Numerical tip:** $e^{1000}$ overflows, so
subtract the largest logit first. It doesn't change the result, because the factor $e^{-\max}$ cancels
between numerator and denominator:

```python
def softmax(z, temperature=1.0):
    z = np.asarray(z, dtype=float) / temperature
    e = np.exp(z - z.max())
    return e / e.sum()
```

## Summary

- A distribution assigns probabilities: a PMF (discrete) or a PDF whose areas are probabilities (continuous).
- $\mathbb{E}[X]$ = probability-weighted average; Var = expected squared deviation; SD = its square root.
- Bernoulli, binomial, uniform, normal and categorical cover most of what you'll need.
- The CLT: means of many draws are approximately normal with SE = $\sigma/\sqrt{n}$; small eval sets give noisy scores.
- Softmax turns logits into a categorical distribution; temperature sharpens ($T < 1$) or flattens ($T > 1$) it.

**Read next:** MML sections 6.2, 6.4 and 6.5; StatQuest videos 02, 03, 06, 22, 25 and 28 (transcripts in the library).
