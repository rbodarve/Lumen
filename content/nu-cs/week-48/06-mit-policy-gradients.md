---
id: w48-06-mit-policy-gradients
title: "MIT lecture 5: policy gradients, simulation and AlphaGo"
week: 48
order: 6
minutes: 30
objectives:
  - explain how a policy network outputs a distribution over discrete or continuous actions
  - compute the policy-gradient loss −log π(a|s)·R and one update of a softmax policy
  - compute the log-probability of a continuous action under a Gaussian policy
  - explain why the driving agent trains in simulation, and the three stages of AlphaGo
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L5.pdf (pp.35-40 policy gradients, P(a|s) over discrete actions, continuous action spaces, a Gaussian policy with mean −1 and variance 0.5; pp.41-47 self-driving case study, the five-step training algorithm, the loss −log P(a_t|s_t) R_t and the gradient update; pp.48-50 RL in real life, the VISTA simulator, end-to-end deployment; pp.51-56 the game of Go, board positions 3^(n²), AlphaGo's supervised, self-play and value stages; pp.57-59 AlphaZero, summary)"}
verified: false
---
# MIT lecture 5: policy gradients, simulation and AlphaGo

The second half of lecture 5 learns the policy itself, not Q. This lesson computes the policy-gradient loss and one update by hand, scores a continuous action, and then follows the lecture's two case studies: a car trained in simulation and AlphaGo.

## Outputting a distribution

A policy network maps a state to a probability distribution over actions, π(a | s).

- **Discrete actions.** A softmax gives one probability per action. The lecture's example outputs 0.9, 0.1 and 0 for three actions a1, a2 and a3. The agent samples from these, so it usually but not always takes a1.
- **Continuous actions.** The network outputs the parameters of a density instead. The lecture's example is a Gaussian over speed, with mean μ = −1 m/s and variance σ² = 0.5. One sample is −0.8 m/s.

The log-density of an action a under N(μ, σ²) is

log π(a) = −½ log(2πσ²) − (a − μ)² / (2σ²).

For a = −0.8 it is −0.612 (density 0.542). Its gradient with respect to μ is (a − μ)/σ² = 0.4: raising μ makes this action more likely. This is how one network handles a continuous action that Q-learning cannot (lesson 5).

## The training algorithm

The lecture's five steps, illustrated by a car drifting off the road:

1. Initialize the agent.
2. Run the policy until the episode ends (here, a crash).
3. Record every state, action and reward.
4. Lower the probability of actions that led to low reward.
5. Raise the probability of actions that led to high reward.

Steps 4 and 5 are one loss (Williams, 1992; REINFORCE):

loss = −log π(a_t | s_t) · R_t,

summed over the steps of the episode, with R_t the discounted return from step t (lesson 5). If R_t > 0, minimizing the loss raises log π(a_t | s_t). If R_t < 0, the loss is minimized by lowering it. With π(a | s) = 0.9 and R_t = 10, the loss is 1.054; with R_t = −10, it is −1.054.

For a softmax policy with logits l, the gradient of this loss with respect to l is R_t·(π − onehot(a_t)). One gradient step with learning rate η is therefore

l ← l + η·R_t·(onehot(a_t) − π).

With logits (0, 0), action 0 and R = 1, η = 1: π = (0.5, 0.5), and the logits become (0.5, −0.5). The chosen action gained probability. With R = −1, it would have lost the same amount.

The slide writes the update as w′ = w + ∇log P(a_t|s_t)·R_t, with no learning rate; real code multiplies by a small η. The estimate is also very noisy, because one episode's return depends on many random choices. Practical methods subtract a baseline, such as the average return, from R_t; this lowers the variance without changing the expected gradient.

## Why the car trains in simulation

Step 2 says "run until termination", and in driving, termination is a crash. The lecture's real-life slide makes the point with a car going off a mountain road. So the agent is trained in **VISTA**, a data-driven simulator that synthesizes new camera views from real driving recordings (Amini et al., IEEE RA-L 2020). The lecture reports that a policy-gradient agent trained only in VISTA then drove a real car on real roads without further training. It calls this the first full-scale autonomous vehicle trained with RL entirely in simulation.

## Go and AlphaGo

Go is played on a 19×19 board, and each point is empty, black or white. That gives 3^(n²) positions on an n×n board: 81 for 2×2 and about 1.74×10^172 for 19×19. The lecture's table says only about 1.2% of those are legal, which still leaves about 2.08×10^170 legal positions, more than the roughly 10^80 atoms in the observable universe. No table or exhaustive search can cover that.

AlphaGo (Silver et al., 2016) trained in three stages:

```
human expert games ──classification──▶ supervised policy network
        ──self-play + policy gradients──▶ RL policy network
        ──self-play games, regression──▶ value network (who wins from here?)
```

1. **Imitation.** A policy network learns to predict the expert's next move: supervised classification.
2. **Self-play.** That network plays against earlier versions of itself and improves with policy gradients, beyond human level.
3. **Intuition.** A value network learns, by regression on self-play games, how likely each board position is to win.

The slides leave out how AlphaGo chooses moves during a game: a Monte Carlo tree search (week 22, lesson 2) that uses the policy network to pick which moves to explore and the value network to judge positions.

**AlphaZero** (Silver et al., 2018) drops stage 1: it learns from self-play alone, starting from random play, and also masters chess and shogi.

## What to keep

- A policy network outputs a distribution: a softmax for discrete actions, density parameters for continuous ones.
- REINFORCE minimizes −log π(a_t|s_t)·R_t: actions followed by high return become more likely.
- For a softmax policy, the update is η·R·(onehot(a) − π) on the logits.
- RL that learns by failing needs a simulator when failure is dangerous.
- AlphaGo: imitate experts, improve by self-play, learn a value network; AlphaZero skips the experts.
