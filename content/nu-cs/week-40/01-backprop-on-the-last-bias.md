---
id: w40-01-backprop-on-the-last-bias
title: Backpropagation on one parameter, the last bias
week: 40
order: 1
minutes: 30
objectives:
  - run the forward pass of the dosage network and compute its sum of squared residuals
  - derive the slope of the loss with respect to the last bias with the chain rule
  - compute step sizes and new values by gradient descent, and know when to stop
  - see that this one-parameter problem has a closed-form answer
sources:
  - {id: nu-ccdeplrl, scope: "2 - Training Neural Networks/Backpropagation/Backpropagation (new).pdf (dosage data, 1-2-1 softplus network, forward passes, SSR, chain rule on b3, step size, repeat)"}
verified: false
---
# Backpropagation on one parameter, the last bias

The new backpropagation deck teaches the method on the smallest problem that still needs a hidden layer. It optimises one parameter first, the bias of the output. This lesson follows that path and checks the deck's numbers.

## The data and the network

Three patients get a drug dose: 0, 0.5 and 1. Only the middle dose works: effectiveness is 0, 1 and 0. No straight line fits that bump, so the network needs a hidden layer.

The network has one input, two hidden units and one output, so 7 parameters:

```text
x ──w1,b1──▶ softplus ──w3──┐
 └──w2,b2──▶ softplus ──w4──┴──(+ b3)──▶ ŷ
```

Softplus is log(1 + eᶻ), a smooth version of ReLU. The output is ŷ = w3·h1 + w4·h2 + b3, with no activation, so it can take any value.

The deck shows the weights only in its figures. The values w1 = 3.34, b1 = −1.43, w2 = −3.53, b2 = 0.57, w3 = −1.22, w4 = −2.30 reproduce all of its printed predictions, so this lesson uses them. Suppose those six are already trained and only b3 is still unknown. Start from b3 = 0.

## Forward pass and loss

With b3 = 0 the three predictions are −2.60, −1.61 and −2.61. The loss is the **sum of squared residuals** (SSR):

```text
SSR = Σ (yᵢ − ŷᵢ)²  ≈  20.4
```

The deck prints 20.33. That is the same sum computed from the rounded predictions −2.6, −1.6 and −2.61, so the gap is rounding, not a mistake in the method.

## The slope by the chain rule

The loss depends on b3 only through the predictions. The chain rule splits the slope into two easy parts:

```text
dSSR/db3 = Σ dSSR/dŷᵢ · dŷᵢ/db3
         = Σ −2(yᵢ − ŷᵢ) · 1
```

The second factor is 1 because b3 is added straight to ŷ. With b3 = 0 the slope is about −15.7: negative, so increasing b3 lowers the loss.

## Step size and repetition

The deck's step size is slope × learning rate. With learning rate 0.1 the step is −1.57, and the new bias is 0 − (−1.57) = 1.57. The predictions become about −1.04, −0.04 and −1.05. The deck prints −1.03, −0.03 and −1.04, again from rounded values. The new slope is −6.26, and the next bias is 1.57 + 0.626 ≈ 2.19, as on the deck. The steps shrink as the slope flattens near the bottom. The deck stops when the step size is very close to zero; a fixed maximum number of steps is the usual second stop rule.

Each step removes 60% of the remaining distance, so after about a dozen steps b3 settles at 2.61.

## A check you can do by hand

For this one parameter, the bottom of the loss has a closed form. Setting the slope to zero gives Σ(yᵢ − ŷᵢ) = 0, so b3 must equal the mean residual of the network without it: b3 = mean(yᵢ − (w3·h1 + w4·h2)) = 2.61. Gradient descent finds the same value. Its worth shows only when many parameters interact and no such formula exists; the next two lessons get there.

## Summary

- The dosage task needs a hidden layer because the response is a bump.
- dSSR/db3 = Σ −2(y − ŷ), because dŷ/db3 = 1.
- Step size = slope × learning rate; stop when steps are tiny or after a maximum count.
- The deck's 20.33 is the SSR of rounded predictions; the exact value is 20.4.
- For b3 alone, the optimum is the mean residual, 2.61.
