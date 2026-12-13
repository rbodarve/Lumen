---
id: w03-10-samples-and-estimates
title: "From a sample to an estimate"
week: 3
order: 10
minutes: 50
objectives:
  - say why the sample variance divides by n − 1
  - compute the standard error of a mean
  - explain what the central limit theorem promises
  - fit a parameter by maximum likelihood, and add a prior
sources:
  - {id: mml-book, scope: "6.4.2 Empirical Means and Covariances", page: 197}
  - {id: mml-book, scope: "8.3.1 Maximum Likelihood Estimation, 8.3.2 Maximum A Posteriori Estimation", page: 271}
  - {id: yt-statquest-statistics, scope: "Videos 07 (estimating mean and variance), 25 (central limit theorem), 28 (standard deviation and standard error), 55 (maximum likelihood)"}
verified: false
---
# From a sample to an estimate

Probability starts from a known distribution and predicts data. Statistics goes the other way: you have data, and you want to know the
distribution behind them. This is also what training does.

## Population and sample

The **population** is everything you care about, such as all future requests. The **sample** is the part that you measured. A number
from the sample is an **estimate** of the true number. Another sample would give another estimate.

A sample must be like the population. If you test a model on easy questions only, more easy questions do not repair the estimate.

## Why divide by n − 1?

Take the delivery times 2, 3 and 10 again. Their mean is 5, and the squared distances are 9, 4 and 25, together 38.

- Dividing by n = 3 gives 12.67.
- Dividing by n − 1 = 2 gives 19.

You want the spread around the **true** mean, but you only know the sample mean. Lesson 6 showed that the sample mean is the number
with the smallest squared loss for these data. So the distances to it are too small, and the first answer is too low on average.
Dividing by n − 1 repairs this exactly on average.

The effect is large for 3 values and tiny for 3,000. But the tools do not agree on a default:

| Tool | Divides by |
|---|---|
| NumPy `x.var()`, `x.std()` | n (write `ddof=1` for n − 1) |
| pandas `s.var()`, `s.std()` | n − 1 |
| `statistics.variance` | n − 1 |

If two programs give slightly different standard deviations, check this first.

## Standard deviation and standard error

These two are often confused:

- The **standard deviation** s says how much single values differ.
- The **standard error** says how much the **mean** would differ from sample to sample.

The last lesson showed that variances of independent values add. From this follows a short formula:

$$\text{SE} = \frac{s}{\sqrt{n}}$$

For the three delivery times: s = √19 = 4.36, and SE = 4.36 / √3 = 2.52. The mean of 5 days is a rough guess.

**The square root is expensive.** For half the error you need 4 times as much data. For a tenth of the error you need 100 times as
much.

More data does not make single values more similar. The standard deviation settles at the true value, and only the standard error goes
to 0.

## The central limit theorem

Throw one die: all six results are equally likely, which is nothing like a bell. Now throw 30 dice, take the mean, and repeat this many
times:

```python
import numpy as np

rng = np.random.default_rng(0)
means = rng.integers(1, 7, size=(100_000, 30)).mean(axis=1)
print(means.mean())   # about 3.50
print(means.std())    # about 0.312
```

A histogram of `means` is a bell curve around 3.5. The formula predicts its width: 1.708 / √30 = 0.312.

This is the **central limit theorem**: the mean of many independent values is approximately normal, whatever the distribution of the
single values is. The distribution needs a finite variance. With a long tail, you also need a larger n before the bell appears.

So you may use the normal distribution for a **mean**, even if the **data** are not normal. The next lesson builds on this.

## Maximum likelihood

Lesson 6 asked which $p$ makes the observed spam most likely. The answer was the share of spam in the data. This method has a name:
**maximum likelihood estimation** (MLE). It works for every model with parameters:

1. Write the probability of the data as a function of the parameters.
2. Take minus the logarithm.
3. Find the parameters with the smallest value, on paper or with gradient descent.

If the errors of a prediction are normal, step 2 gives the squared loss plus a constant. So linear regression with the squared loss is
maximum likelihood too. Choosing a loss means choosing a distribution for the errors.

## When the sample is small: add a prior

A new button got 3 clicks from 3 visitors. Maximum likelihood says: the click probability is 1. Nobody believes that.

Bayes' theorem lets you add what you knew before. Take the $p$ with the largest **posterior**. This is **maximum a posteriori**
estimation (MAP):

$$\text{largest value of} \quad \ln(\text{likelihood}) + \ln(\text{prior})$$

Use the prior $p(1-p)$, which is highest at 0.5 and 0 at both ends. Now you maximise $p^3 \cdot p(1-p) = p^4(1-p)$. The result is
p = 4/5 = 0.8. The prior acts like two extra visitors: one who clicked and one who did not.

| Data | MLE | MAP |
|---|---|---|
| 3 of 3 | 1.000 | 0.800 |
| 4 of 10 | 0.400 | 0.417 |
| 300 of 300 | 1.000 | 0.997 |

With much data the prior hardly matters. With little data it protects you from extreme answers.

You will meet this again in week 4. A normal prior around 0 on the weights of a model adds a penalty for large weights to the loss.
That is **L2 regularization**.

## Summary

- Divide by n − 1 to estimate a variance from a sample. Check the default of your tool.
- Standard error = s / √n: the uncertainty of the mean. Four times the data gives half the error.
- Central limit theorem: means are approximately normal, even if the data are not.
- MLE picks the parameters that make the data most likely. MAP adds a prior, which helps with small samples.
