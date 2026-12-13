---
id: w03-06-minimising-squared-and-log-loss
title: "Finding the minimum: squared loss and log loss"
week: 3
order: 6
minutes: 50
objectives:
  - find the smallest value of a function with its derivative
  - show that the mean minimises the squared loss
  - explain where the log loss comes from
  - say why code adds logarithms and does not multiply probabilities
sources:
  - {id: dlai-slides-math, scope: "C2_W1.pdf p. 864-894 (minima and maxima), p. 914-978 (squared loss), p. 1040-1102 (log loss)"}
verified: false
---
# Finding the minimum: squared loss and log loss

A **loss** is a number that says how wrong a model is. Training looks for the weights with the smallest loss. Two losses cover most
of machine learning: the squared loss for numbers, and the log loss for classes. Here you derive both on examples small enough for
paper.

## Flat points are candidates

At the bottom of a valley the curve is flat, so the derivative is 0. This gives a plan:

1. Compute the derivative.
2. Solve "derivative = 0".
3. Compare the function values of all the candidates.

Step 3 is needed because a flat point is not always the lowest point. Take $f(x) = x^3 - 3x$ for $x$ from −3 to 2. The derivative
$3x^2 - 3$ is 0 at $x = -1$ and $x = 1$.

| x | f(x) | What it is |
|---|---|---|
| −3 | −18 | left end: **the smallest value** |
| −1 | 2 | flat: a local maximum |
| 1 | −2 | flat: a local minimum |
| 2 | 2 | right end |

A **local minimum** is lower than its neighbours. The **global minimum** is the lowest of all. Here the global minimum is at an end
of the interval, where the derivative is not 0. So add the ends to the list of candidates.

## Squared loss: the answer is the mean

Three delivery times are 2, 3 and 10 days. Which single number $x$ describes them best? Punish each miss by its square:

$$L(x) = (x - 2)^2 + (x - 3)^2 + (x - 10)^2$$

By the chain rule, $L'(x) = 2(x - 2) + 2(x - 3) + 2(x - 10)$. Set it to 0 and divide by 2:

$$3x - 15 = 0 \quad\Rightarrow\quad x = 5$$

That is the **mean**, (2 + 3 + 10) / 3. The same steps work for every list of numbers. So a model that is trained with the squared
loss learns to predict averages.

The curve has only one flat point and rises on both sides, so here the flat point really is the global minimum.

**The squared loss is sensitive to outliers.** Compare it with the sum of absolute misses:

| x | Squared loss | Absolute loss |
|---|---|---|
| 3 | 50 | **8** |
| 4 | 41 | 9 |
| 5 | **38** | 10 |
| 6 | 41 | 11 |

The absolute loss prefers 3, the **median**. The one slow delivery pulled the mean to 5, but not the median. Choose the loss that
fits the question: a typical customer waits 3 days, but the total waiting time depends on the mean.

## Log loss: make the data likely

Now the data are classes. In a sample of 10 messages, 4 are spam. A very simple model says: "Every message is spam with probability
$p$." Which $p$ fits best?

Choose the $p$ that makes the observed data most likely. If the messages are independent, their probabilities multiply. This is the
**likelihood**:

$$p \cdot p \cdot p \cdot p \cdot (1-p)^6 = p^4 (1-p)^6$$

The derivative of such a product is unpleasant. So take the logarithm, which turns products into sums. The logarithm always grows
when its input grows, so the best $p$ stays the same:

$$\ln\left(p^4 (1-p)^6\right) = 4 \ln p + 6 \ln(1-p)$$

The logarithm of a probability is negative or 0. With a minus sign in front it becomes a loss: smaller is better. This is the
**log loss**. Its derivative is easy:

$$L(p) = -4 \ln p - 6 \ln(1-p) \qquad L'(p) = -\frac{4}{p} + \frac{6}{1-p}$$

Set it to 0: $4(1-p) = 6p$, so $p = 0.4$. The best probability is the share of spam in the data, as you would hope.

| p | Log loss |
|---|---|
| 0.3 | 6.956 |
| 0.4 | **6.730** |
| 0.5 | 6.931 |
| 0.7 | 8.651 |

A real classifier gives every message its own $p$. Its loss for one message is minus the logarithm of the probability that it gave to
the true class:

- true class with probability 0.9: the loss is 0.105;
- with probability 0.5: 0.693;
- with probability 0.01: 4.605. Being confident and wrong is expensive.

Language models are trained with the same formula: the mean of minus the logarithm of the probability of the true next token. There
it is called the **cross-entropy** loss.

## Two practical reasons for care

**Products of probabilities vanish.** A computer cannot store very small numbers:

```python
import math

print(0.5 ** 1000)            # about 9.3e-302
print(0.5 ** 1100)            # 0.0   the information is gone
print(1100 * math.log(0.5))   # about -762.46
```

Rounding to 0 like this is called **underflow**. Sums of logarithms do not have this problem.

**A probability of exactly 0 breaks the loss.** Near 0 the logarithm falls without limit, and Python raises an error for
`math.log(0)`. In your own code, keep every probability a little away from 0 and 1 (**clipping**). Deep learning libraries go one step
further: they take the raw scores and combine the sigmoid or softmax with the logarithm in one safe formula. In PyTorch this is
`BCEWithLogitsLoss` or `CrossEntropyLoss`. Give them raw scores, not probabilities.

## A limit of this method

"Set the derivative to 0 and solve" worked because the equations were short. For a neural network there is no such solution on paper.
The next lesson keeps the derivative but drops the solving: it walks downhill in small steps.

## Summary

- Candidates for the minimum: flat points and the ends of the interval. Compare their values.
- Squared loss → mean. Absolute loss → median, which is less sensitive to outliers.
- Log loss = minus the log of the likelihood of the data.
- Add logarithms, do not multiply probabilities, and never take the log of 0.
