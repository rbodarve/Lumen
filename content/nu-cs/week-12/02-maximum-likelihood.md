---
id: w12-02-maximum-likelihood
title: "How the S-curve is fitted: the logit axis and maximum likelihood"
week: 12
order: 2
minutes: 40
objectives:
  - explain why least squares cannot fit a line on the log-odds axis
  - "follow the slides' procedure: project points onto a candidate line, convert to probabilities, multiply likelihoods"
  - compute a likelihood and log-likelihood for a small example by hand
  - derive the sigmoid from the logit equation
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/Logistic Regression (Math).pdf (logit transform, maximum likelihood, logit function and the equation of the line, MLE)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/Introduction to Logistic Regression.pdf (obesity example, linear vs logistic regression)"}
verified: false
---
# How the S-curve is fitted: the logit axis and maximum likelihood

Week 11 fitted logistic regression with gradient ascent on the log-likelihood. The course's math slides tell the same story in
pictures, with an obesity example: weight on the x-axis, "obese" (1) or "not obese" (0) on the y-axis. This lesson walks through
those pictures in words and numbers, so you can connect them to the formulas.

## The picture from the introduction slides

Linear regression draws a straight line through the data and measures vertical residuals. The introduction slides point out that
logistic regression is fitted differently. It draws an **S-curve** from 0 to 1, read as "probability of obese given weight".
A very heavy person gets a high probability, and a person of average weight in this data gets about 50%. With a 0.5 threshold, the
curve becomes a classifier. Like linear regression, it can use several inputs, continuous (weight, age) or discrete (blood type,
after encoding).

## Step 1: move to the log-odds axis

A straight line is easy to work with. So the math slides change the y-axis from probability to **log-odds** with the logit from
lesson 1. On that axis, the S-curve becomes a straight line `log(odds) = b + w·weight`.

The catch: the data points themselves have probability 1 or 0. Their log-odds are

```
logit(1) = ln(1/0) = +∞        logit(0) = ln(0/1) = −∞
```

Every obese person sits at +∞ and every non-obese person at −∞. The residuals from any line are infinite. **Least squares is
impossible** on this axis. The slides conclude that we need a different criterion: likelihood.

## Step 2: score a candidate line by likelihood

The slides' procedure for one candidate line:

1. **Project** each person onto the line to read their candidate log-odds. One person sits at −2.1, another at 2.1.
2. **Convert** each log-odds to a probability with the sigmoid. σ(−2.1) = 0.11, which the slides round to 0.1. σ(2.1) = 0.89.
3. **Read the likelihood** of each person's *observed* label:
   - obese person: the likelihood is p;
   - not-obese person: the likelihood is 1 − p.
4. **Multiply** all the individual likelihoods.

The slides' example has five obese people with p = 0.49, 0.9, 0.91, 0.91, 0.92, and four non-obese people with p = 0.9, 0.3,
0.01, 0.1:

```
L = 0.49 × 0.9 × 0.91 × 0.91 × 0.92 × (1 − 0.9) × (1 − 0.3) × (1 − 0.01) × (1 − 0.1)
  ≈ 0.0210
```

The not-obese person with p = 0.9 contributes a factor of 0.1. That one badly placed point does the most damage.

## Step 3: use the log

Statisticians prefer the log of the likelihood: a sum of logs instead of a product.

```
ln L = ln 0.49 + ln 0.9 + … + ln(1 − 0.1) ≈ −3.87
```

(With base-10 logs it would be −1.68. The best line is the same either way, because log is increasing.) A product of thousands of
numbers below 1 underflows to 0.0 in floating point. The sum of logs stays a manageable negative number.

## Step 4: rotate to the best line

Try another candidate line: shift it, tilt it, and recompute ln L. **Maximum likelihood estimation (MLE)** picks the line with the
largest log-likelihood. The slides describe "rotating" the line by hand. Software does it with gradient-based optimisation: the
gradient ascent from week 11, or the lbfgs solver in scikit-learn.

The slides' definition of MLE: choose the parameter values that make the observed data most probable under the model.

## From the line back to the S-curve

The slides finish with algebra. Start from the line on the log-odds axis and solve for p:

```
ln( p / (1 − p) ) = b + w·x
      p / (1 − p) = e^(b + w·x)                  exponentiate
                p = e^(b + w·x) (1 − p)           multiply by (1 − p)
    p (1 + e^(b+w·x)) = e^(b + w·x)
                p = e^(b + w·x) / (1 + e^(b + w·x)) = 1 / (1 + e^−(b + w·x))
```

That last form is the sigmoid of the linear score. The line on the log-odds axis and the S-curve on the probability axis are the
same model.

## Connection to log loss

Week 11's log loss is the negative average log-likelihood: J = −ln L / n. For the slides' nine people, J = 3.87 / 9 ≈ 0.43.
Maximising ln L and minimising log loss always pick the same line.
