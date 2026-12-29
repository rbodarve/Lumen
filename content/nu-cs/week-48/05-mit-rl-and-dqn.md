---
id: w48-05-mit-rl-and-dqn
title: "MIT lecture 5: returns, Q-values and deep Q-networks"
week: 48
order: 5
minutes: 30
objectives:
  - compute discounted returns and correct the exponent on the lecture's slide
  - compute a deep Q-network's target and loss for one transition
  - pick the greedy action from a vector of Q-values
  - name two limits of Q-learning that motivate policy gradients
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L5.pdf (pp.1-7 three classes of learning, the apple example; pp.8-16 agent, environment, actions, observations, state, reward, total reward; pp.17-20 discounted reward, the Q-function, the optimal policy as argmax of Q; pp.21-24 value learning vs policy learning, the Breakout cases A and B; pp.25-31 deep Q-networks, two input designs, target, prediction and Q-loss, worked argmax; pp.32-34 Atari results, downsides of Q-learning)"}
verified: false
---
# MIT lecture 5: returns, Q-values and deep Q-networks

MIT 6.S191's fifth lecture (dated 10 January 2024) introduces deep reinforcement learning. Weeks 20–22 covered the theory with tables. This lesson maps the lecture's terms onto that theory, fixes one formula and computes a deep Q-network's loss.

## Three kinds of learning

The lecture contrasts supervised learning (data x with labels y), unsupervised learning (only x) and reinforcement learning (state-action pairs, with the goal of maximizing future reward over many steps). Its example is an apple: the RL lesson is not a label or a similarity, but "eat this, because it keeps you alive".

```
            action a_t
  agent ───────────────▶ environment
    ▲                         │
    └──── state s_{t+1}, reward r_t ────┘
```

The agent acts, the environment changes state and returns a reward (week 20, lesson 1).

## Returns and the discount exponent

The total reward from time t is R_t = Σ_{i=t}^∞ r_i. Future rewards are usually discounted with a factor γ between 0 and 1 (week 20, lesson 3):

R_t = r_t + γ·r_{t+1} + γ²·r_{t+2} + … = Σ_{i=t}^∞ γ^{i−t} r_i.

The lecture's discount slide writes γ^i instead of γ^{i−t}. That is correct only for t = 0. For later t, every term gets an extra factor γ^t. With four rewards of 1 and γ = 0.9, the correct return from t = 2 is 1 + 0.9 = 1.9. The slide's version gives 0.81 + 0.729 = 1.539. The expansion slide repeats the slip (γ^t r_t + γ^{t+1} r_{t+1} + …), but the Q-function slide right after it writes the correct r_t + γ·r_{t+1} + γ²·r_{t+2} + …, so the slides contradict each other. The reward that arrives now always has weight 1.

The slide also says 0 < γ < 1. For episodes with a fixed end, γ = 1 is fine; γ < 1 is needed only to keep infinite sums finite.

## The Q-function and the policy

The **Q-function** Q(s, a) is the expected return after taking action a in state s and acting well afterwards (week 20, lesson 4). If you know Q, the best policy is

π*(s) = argmax_a Q(s, a).

The lecture splits deep RL into two families:

- **value learning**: learn Q, then act with argmax;
- **policy learning**: learn the policy π(a | s) directly, then sample actions from it (lesson 6).

The Breakout slides compare two plays. In case A the ball comes straight down and the paddle stays under it. In case B the paddle hits the ball at an angle. B looks riskier, but it sends the ball around the side, where it breaks many bricks from behind. The point: Q-values are hard to guess by hand, so we learn them.

## Deep Q-networks

A table cannot hold a Q-value for every Atari screen, so a deep Q-network (DQN; Mnih et al., 2015) approximates Q with a neural network (week 21, lesson 6). The lecture shows two designs: the state and one action go in and one Q-value comes out, or only the state goes in and one Q-value per action comes out. The second needs one forward pass to compare all actions, so DQN uses it.

The loss comes from the Bellman equation (week 21, lesson 5):

- **target** = r + γ·max_{a'} Q(s', a'), the reward plus the discounted value of the best next action;
- **prediction** = Q(s, a);
- **loss** = (target − prediction)².

Example: r = 1, γ = 0.9, Q(s', ·) = (2, 5, 3) and Q(s, a) = 4. The target is 1 + 0.9·5 = 5.5, and the loss is (5.5 − 4)² = 2.25. If s' ends the episode, there is no next value, and the target is just r.

The lecture's summary slide has Q-values (20, 3, 0) for three actions, so the policy picks the first.

Two details of the real DQN are missing from the slides. An **experience replay** buffer stores past transitions and trains on random batches of them, which breaks the correlation between consecutive frames. A **target network**, a copy of Q updated only every few thousand steps, computes the target, so the target does not move with every update.

## Results and limits

On the Atari benchmark, the lecture reports DQN above human level on about half. The best ratios are in Video Pinball (2,539%), Boxing (1,707%) and Breakout (1,327%). Montezuma's Revenge scores 0%: its rewards are so rare that random exploration never finds one.

The lecture names two limits of Q-learning:

1. **Small, discrete action spaces.** argmax over actions needs a list of actions. A steering angle is continuous, so there is nothing finite to take the max over.
2. **Deterministic policies.** argmax always picks the same action in the same state. Some problems need a random policy, for example rock-paper-scissors against an opponent who adapts.

Policy gradients (lesson 6) address both.

## What to keep

- R_t = Σ γ^{i−t} r_i: the exponent counts steps from now, not from the start.
- DQN regresses Q(s, a) onto r + γ·max Q(s', ·), or onto r at the end of an episode.
- Value learning acts by argmax, so it needs discrete actions and gives a deterministic policy.
