---
id: w03-11-confidence-and-tests
title: "Confidence intervals and hypothesis tests"
week: 3
order: 11
minutes: 55
objectives:
  - compute a 95% confidence interval for an accuracy
  - use the bootstrap for a number that has no simple formula
  - say what a p-value means, and what it does not mean
  - avoid false discoveries when you run many tests
sources:
  - {id: yt-statquest-statistics, scope: "Videos 30 (bootstrapping), 11 (p-values), 16 (power), 14 (p-hacking)"}
verified: false
---
# Confidence intervals and hypothesis tests

Model A answers 80 of 100 test questions correctly. Model B answers 86 of 100. Is B better, or was it lucky? This lesson gives you two
tools for such questions: an interval and a test.

## A confidence interval for an accuracy

One answer is right (1) or wrong (0), with variance $p(1-p)$. So the standard error of an accuracy is:

$$\text{SE} = \sqrt{\frac{p(1-p)}{n}} = \sqrt{\frac{0.8 \cdot 0.2}{100}} = 0.04$$

The mean is approximately normal, and 95% of a normal distribution lies within 1.96 standard deviations. That gives the **95%
confidence interval**: estimate ± 1.96 · SE.

| Questions | SE | 95% interval for an accuracy of 0.80 |
|---|---|---|
| 100 | 0.04 | 0.722 to 0.878 |
| 400 | 0.02 | 0.761 to 0.839 |
| 1,600 | 0.01 | 0.780 to 0.820 |

With 100 questions, "80%" means "somewhere from 72% to 88%". Write the interval next to the number.

**What the 95% means.** If you repeat the whole experiment many times, about 95% of the intervals contain the true value. It is a
promise about the method. It is not the probability that this one interval is right.

**A limit.** For 100 correct of 100, the formula gives SE = 0, as if you were certain. Near 0 or 1, use a better formula, such as the
Wilson interval. For 100 of 100 it starts at 0.963.

## The bootstrap: an interval for any number

For a median or a 95th percentile there is no simple formula. The **bootstrap** uses the computer:

1. Draw n values from your n data values **with replacement**. Some values come twice, others not at all.
2. Compute your number, for example the median.
3. Repeat this some thousand times.
4. Take the range that holds the middle 95% of the results.

```python
import numpy as np

times = np.array([0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5, 1.9, 2.4, 6.0])   # seconds
rng = np.random.default_rng(0)
samples = rng.choice(times, size=(10_000, len(times)))     # with replacement
medians = np.median(samples, axis=1)
print(np.median(times))                        # 1.25
print(np.percentile(medians, [2.5, 97.5]))     # about 1.0 and 1.9
```

The same steps for the mean (1.81) give about 1.13 to 2.86. That interval is wide, because one slow answer pulls the mean.

The bootstrap cannot invent what is not in the data. With very few values, or for an extreme number such as the maximum, do not trust
it.

## Hypothesis tests

A test starts with the boring explanation, the **null hypothesis**: "A and B are equally good, and the difference is luck". Then it
asks how surprising your data would be:

> The **p-value** is the probability of a difference at least as large as yours, **if the null hypothesis is true**.

If it is below a limit that you chose before, usually 0.05, you reject the null hypothesis.

You can compute it by shuffling. If A and B are equally good, the labels "A" and "B" mean nothing. So mix all 200 results, split them
into two new groups of 100, and note the difference. Repeat this many times. The p-value is the share of shuffles with a difference of
at least 0.06, in either direction. This is a **permutation test**. Here the result is about 0.35.

So equal models would show such a difference in about one of three experiments. 86 against 80 is weak evidence. With 1,000 questions
for each model and the same accuracies, the p-value is about 0.0004.

**Use the pairs.** If both models answered the **same** questions, do not mix all the results. Look at the questions where exactly one
model was right. This removes the noise from easy and hard questions, so you need fewer questions.

## What a p-value does not say

- It is **not** the probability that the null hypothesis is true.
- A large p-value does **not** prove that the models are equal. Perhaps you had too little data.
- A small p-value does **not** mean a large difference. With a million questions, a useless gain of 0.1 points can be significant.

So report the difference with its interval, not only the p-value.

## Two kinds of mistakes

| | Null is true: no difference | Null is false: a real difference |
|---|---|---|
| You reject it | false positive (type I) | right |
| You do not reject it | right | false negative (type II) |

The limit 0.05 fixes the false positives: 5% of the tests without a real difference. The **power** of a test is the probability that it
finds a real difference. It grows with the sample size and with the size of the difference. Choose the number of questions **before**
you start.

## Many tests, many false discoveries

You try 20 prompts that are all no better than the old one. Each test has a 5% chance of a false positive. If the tests are
independent, the probability of at least one "winner" is:

$$1 - 0.95^{20} \approx 0.64$$

Reporting only the winner is called **p-hacking**. So is adding data until p falls below 0.05. Three ways to stay honest:

- Decide the question, the measure and the sample size before you look.
- Divide the limit by the number of tests (the Bonferroni correction): 0.05 / 20 = 0.0025.
- Test the winner again on **new** questions. This is the simplest and the best check.

A leaderboard has the same problem. The best of many similar models was probably also the luckiest.

## Summary

- 95% interval for an accuracy: p ± 1.96 · √(p(1 − p)/n). A hundred questions give about ± 8 points.
- Bootstrap: resample with replacement, compute, repeat, take the middle 95%.
- p-value: how often luck alone would give a difference at least this large.
- Many tests produce false winners. Confirm the winner on new data.
