---
id: w21-01-bandits-epsilon-greedy
title: "Multi-armed bandits: action values, regret, ε-greedy and optimistic starts"
week: 21
order: 1
minutes: 40
objectives:
  - define the multi-armed bandit problem, action values and regret
  - estimate action values with the incremental sample mean
  - explain why pure greedy play can lock onto a bad arm
  - compare ε-greedy and optimistic initial values by cumulative regret
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/Module 2 - More on RL Concepts, Multi-Arm Bandits.pdf (exploration and exploitation, examples)"}
  - {id: nu-ccrnflrl, scope: "Week 4/Module 3 - Multi-Arm Bandits.pdf (exploration vs exploitation, restaurant and advertising examples, multi-arm bandits)"}
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 9 - Exploration and Exploitation, Multiarm Bandits.pdf (multi-armed bandits, regret, greedy and ε-greedy algorithms, optimistic initialisation)"}
verified: false
---
# Multi-armed bandits: action values, regret, ε-greedy and optimistic starts

A bandit is an MDP with a single state. You face K slot machines ("one-armed bandits"); each pull of arm i pays a random reward from its
own unknown distribution. The goal is the largest total reward over many pulls. With no states to move between, the problem is pure
**exploration versus exploitation** (week 20, lesson 1): the course's examples are choosing a restaurant, choosing which advert to
show and choosing where to drill for oil.

## Action values and regret

The **action value** q(a) is the expected reward of arm a. The best arm has value v* = max_a q(a). Each pull of a worse arm costs, on
average, v* − q(a). The total of these costs is the **regret**:

> regret after T pulls = Σ_t ( v* − q(A_t) )

Maximising total reward and minimising regret are the same goal, but regret makes algorithms comparable: a good algorithm's regret grows
ever more slowly (its curve flattens); a bad one's grows in a straight line forever.

## Estimating the values

Keep a count N(a) and an estimate Q(a) for each arm. After pulling a and receiving R, update the sample mean incrementally (week 20,
lesson 6):

> N(a) ← N(a) + 1;   Q(a) ← Q(a) + (R − Q(a)) / N(a)

## The experiment

All results below use one bandit with ten Bernoulli arms (reward 1 with probability θ, else 0), θ = 0.10, 0.50, 0.60, **0.80**, 0.30,
0.20, 0.75, 0.40, 0.55, 0.35. The best arm is arm 3 (θ = 0.8). Each algorithm plays 2 000 pulls; regret is averaged over 100 runs.

| algorithm | regret after 100 | after 500 | after 2 000 |
|:--|--:|--:|--:|
| greedy, estimates start at 0 | 70.0 | 350.0 | 1 400.0 |
| ε-greedy, ε = 0.01 | 62.7 | 194.9 | 323.4 |
| ε-greedy, ε = 0.1 | 29.7 | 60.8 | 136.4 |
| greedy, optimistic start (estimates 1) | 11.8 | 36.6 | 122.9 |

## Greedy locks in

Pure greedy always pulls the arm with the highest estimate. Starting from all zeros with ties broken towards the first arm, it pulls arm 0
(θ = 0.1) and never stops: a reward of 1 makes arm 0 look best, and a reward of 0 leaves all estimates tied at 0 again. Its regret grows by
exactly 0.7 per pull, 1 400 after 2 000 pulls. Greedy can lock onto a bad arm forever because it never collects evidence about the others.
Silver calls this linear regret.

## ε-greedy

With probability ε pick a random arm, otherwise the greedy one. Every arm keeps being tried, so the estimates eventually become right and
the greedy choice becomes the best arm. Over the 100 runs, ε = 0.1 pulled the best arm 57% of the time (86% in the seed-0 run alone). In 32 runs the
0.75 arm got the most pulls, because 2 000 pulls are few for telling 0.8 from 0.75. The price is permanent: even when
it knows the best arm, ε-greedy still explores 10% of the time, so its regret keeps growing in a straight line, just a shallow one. ε =
0.01 explores too little to find the best arm quickly.

Decaying ε over time (explore a lot early, little later) removes the permanent cost if the schedule is chosen well; Silver shows that a
good schedule needs knowledge of the gaps between arms, which you do not have.

## Optimistic initial values

Start every estimate at the highest possible reward (1 here) and play greedily. Every untried arm looks excellent, so the agent tries each
one; real rewards pull the estimates down until the truly good arms remain on top. Optimism produced the lowest regret of this table at
every checkpoint. It still offers no guarantee: the best arm was the most-pulled arm in only 52 of the 100 runs; in 34 runs the agent settled on the 0.75 arm instead, because once the
estimates are realistic, greedy play stops exploring. The course's `EpsilonGreedy` solver uses this trick by default
(`init_proba=1.0`).

## Common mistakes

- Judging an algorithm by one run: bandit results are noisy, so average many runs.
- Breaking ties always towards the first arm without noticing (it is what locked greedy onto arm 0).
- Leaving ε fixed and expecting regret to stop growing.
