---
id: w21-02-ucb-thompson
title: "Optimism and probability matching: UCB1, Bayesian UCB and Thompson sampling"
week: 21
order: 2
minutes: 40
objectives:
  - explain "optimism in the face of uncertainty" and compute UCB1 scores
  - keep a Beta posterior for a Bernoulli arm and compute its mean and spread
  - describe Bayesian UCB and Thompson sampling
  - compare all methods by regret on the same bandit
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 9 - Exploration and Exploitation, Multiarm Bandits.pdf (lower bound, optimism in the face of uncertainty, upper confidence bounds, UCB1, Bayesian bandits, probability matching, Thompson sampling)"}
  - {id: nu-ccrnflrl, scope: "Week 5/Module 3 - Multi Arm Bandit Draft/solvers.py (UCB1, BayesianUCB, ThompsonSampling)"}
verified: false
---
# Optimism and probability matching: UCB1, Bayesian UCB and Thompson sampling

ε-greedy explores blindly: a random arm is as likely to be one you have tried 500 times as one you have tried twice. The methods in this
lesson explore **where the uncertainty is**.

## How good can an algorithm be?

Silver quotes a lower bound (Lai and Robbins): no algorithm can keep regret below a curve that grows like log T, and the constant is
larger when arms are hard to tell apart (close means). So the aim is regret that grows **logarithmically**, not linearly as with greedy or
fixed ε.

## Optimism in the face of uncertainty

Give each arm an upper confidence bound: a value that the true mean is unlikely to exceed. Pick the arm with the highest bound. An arm can
have a high bound for two reasons: its estimate is high (exploit), or it has been tried rarely so its bound is wide (explore). Every pull
narrows the bound, so a bad arm's bound eventually falls below the best arm's.

**UCB1** uses Hoeffding's inequality to set the bound:

> choose arg max_a [ Q(a) + √( 2 ln t / N(a) ) ]

The bonus grows slowly with time t (so every arm is revisited now and then) and shrinks with the arm's count N(a). The course's solver adds
1 to N(a) in the denominator, so untried arms do not divide by zero, and starts estimates at 1.

## Bayesian bandits

For 0/1 rewards there is an exact way to describe what you know about θ, the arm's success probability: a **Beta(α, β)** distribution.
Start with Beta(1, 1), uniform on [0, 1]. After each pull add 1 to α on a success or to β on a failure. The posterior mean is α / (α + β)
and its standard deviation is

> √( αβ / ((α + β)² (α + β + 1)) )

After 3 successes and 1 failure: Beta(4, 2), mean 0.667, SD 0.178. After 30 and 10: Beta(31, 11), mean 0.738, SD 0.067. Same ratio, far
less uncertainty.

- **Bayesian UCB** picks the arm with the highest mean + c · SD (the course uses c = 3).
- **Thompson sampling** draws one sample θ̃ from each arm's posterior and pulls the arm with the largest sample. An arm is chosen with
  exactly the probability that it is the best, given what you know: *probability matching*. It needs no tuning constant.

The course's `BayesianUCB` comments its update as "Update Gaussian posterior". The posterior it updates is the Beta distribution; the
comment is wrong, the code is right.

## The comparison

The ten-arm bandit from lesson 1, 2 000 pulls, regret averaged over 100 runs:

| algorithm | after 100 | after 500 | after 2 000 |
|:--|--:|--:|--:|
| ε-greedy, ε = 0.1 | 29.7 | 60.8 | 136.4 |
| optimistic greedy | 11.8 | 36.6 | 122.9 |
| UCB1 (course version) | 24.5 | 87.1 | 199.5 |
| Bayesian UCB, c = 3 | 16.2 | **31.1** | **50.5** |
| Thompson sampling | 16.8 | 35.7 | 55.5 |

The two Bayesian methods have the lowest regret after 500 and after 2 000 pulls; after 2 000 it is less than half of ε-greedy's. Over the
100 runs they pulled the best arm about 78% of the time (92–93% in the seed-0 run alone).

UCB1 does worse than ε-greedy here, and that is not a contradiction. Its Hoeffding bound holds for *any* rewards in [0, 1], so for these
arms it is very wide, and it keeps re-checking arms whose means are close to the best (0.75, 0.60, 0.55). Its guarantee is about the long
run: its regret grows like log T, while ε-greedy's grows linearly, so over a long enough horizon UCB1 must win. Over 2 000 pulls, the
horizon matters as much as the algorithm.

## Choosing

```
need a guarantee, any bounded rewards        → UCB1
0/1 or other rewards with a conjugate prior  → Thompson sampling (no constant to tune) or Bayesian UCB
simple baseline, non-stationary arms         → ε-greedy with a constant step size
```


## Common mistakes

- Concluding from one horizon that an algorithm is better in general.
- Forgetting that UCB1's bonus needs the count of each arm; an untried arm must be handled (try each once, or add 1).
- Using a Gaussian posterior for 0/1 rewards when the Beta posterior is exact.
