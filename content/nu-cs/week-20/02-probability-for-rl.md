---
id: w20-02-probability-for-rl
title: "The probability RL needs: random variables, conditional probability and expectation"
week: 20
order: 2
minutes: 35
objectives:
  - write the probability mass function of a discrete random variable
  - compute conditional probabilities by shrinking the outcome space
  - compute an expected value and connect it to a sample mean
  - explain why every value in RL is an expectation
sources:
  - {id: nu-ccrnflrl, scope: "Week 1/Module 1 - Probability Review.pdf (probability, random variables, PMF, normal distribution, conditional probability, card example, expectation)"}
verified: false
---
# The probability RL needs: random variables, conditional probability and expectation

RL is built on three ideas from the course's probability review: a random variable, a conditional probability and an expectation. The
environment's next state is a random variable that depends on the current state and action. A value function is an expectation. This
lesson reviews the three with the module's examples and then shows where each one appears.

## Random variables and their PMF

A random variable is a number that depends on the outcome of a random experiment. The module's example: toss a fair coin three times and
let X be the number of heads. Of the 8 equally likely sequences:

| x | sequences | P(X = x) |
|--:|:--|--:|
| 0 | TTT | 1/8 |
| 1 | HTT, THT, TTH | 3/8 |
| 2 | HHT, HTH, THH | 3/8 |
| 3 | HHH | 1/8 |

This table is the **probability mass function** (PMF). The probabilities are non-negative and sum to 1. For n tosses,
P(X = k) = C(n, k) / 2ⁿ, the binomial distribution.

A continuous variable has a density instead. The module's example is the normal distribution: a symmetric bell with mean μ and standard
deviation σ, total area 1, and mean = median = mode. Noisy rewards are often modelled as normal around a true mean (week 21's bandits).

## Conditional probability

Knowing that one event happened changes the probability of another:

> P(A | B) = P(A and B) / P(B)

The module's cards: a standard deck of 52, with 13 hearts and 26 red cards.

- P(heart) = 13 / 52 = 25%.
- You are told the card is red. Now only the 26 red cards are possible, and 13 of them are hearts: P(heart | red) = 13 / 26 = 50%.

Conditioning shrinks the outcome space to the cards still possible. The module also defines face cards (kings, queens, jacks: 12 cards):
P(face) = 12 / 52 ≈ 0.231, and P(face | red) = 6 / 26 ≈ 0.231. Learning "red" does not change the chance of a face card: the two events
are **independent**. P(heart | face) = 3 / 12 = 0.25 = P(heart), also independent.

In RL, the environment is described by conditional probabilities: P(s' | s, a), the probability of the next state given the current state
and action, and the policy π(a | s), the probability of an action given the state.

## Expectation

The expected value of a discrete random variable is its probability-weighted average:

> E[X] = Σ x · P(X = x)

For the three tosses: 0 · 1/8 + 1 · 3/8 + 2 · 3/8 + 3 · 1/8 = 12/8 = 1.5 heads. For one fair die: (1 + 2 + ... + 6) / 6 = 3.5.

The expectation is a long-run average. Rolling a die with NumPy (`np.random.default_rng(0).integers(1, 7, 10_000)`), the mean of the first 10 rolls was 2.8, of the first 100 3.62,
and of 10 000 rolls 3.5045. The module makes the same point with coins: a few tosses rarely give exactly 50% heads; many tosses get close.
This is the **law of large numbers**, and it is the basis of Monte Carlo methods (lesson 6): average many sampled returns and you approach
the expected return.

## Where these appear in RL

```
policy        π(a | s)            conditional probability of an action
dynamics      P(s' | s, a)        conditional probability of the next state
return        G = R1 + γR2 + ...  a random variable (it depends on random actions and transitions)
value         v(s) = E[G | S = s] an expectation, conditioned on the start state
Monte Carlo   average of sampled G → v(s), by the law of large numbers
```

Every value in RL is a conditional expectation of a random return. Keep that sentence in mind for lessons 3–6.

## Common mistakes

- Forgetting to shrink the outcome space when conditioning (P(heart | red) is 1/2, not 1/4).
- Confusing "independent" with "mutually exclusive". Hearts and face cards overlap, yet they are independent.
- Treating a sample mean from a few trials as the expectation.
