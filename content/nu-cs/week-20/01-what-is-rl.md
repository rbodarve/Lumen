---
id: w20-01-what-is-rl
title: "What reinforcement learning is: agent, environment, reward and the parts of an agent"
week: 20
order: 1
minutes: 40
objectives:
  - distinguish reinforcement learning from supervised and unsupervised learning
  - describe the agent–environment loop and the reward hypothesis
  - explain history, state and the Markov property
  - name the parts of an agent (policy, value function, model) and the main kinds of agents
sources:
  - {id: nu-ccrnflrl, scope: "Week 1/CCRNFLRL - Reinforcement Learning [REVISED].pdf (course description, course outcomes, course topics)"}
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 1 - Introduction to RL.pdf (about RL, the RL problem, inside an RL agent, problems within RL)"}
verified: false
---
# What reinforcement learning is: agent, environment, reward and the parts of an agent

The machine-learning weeks are finished. The next part of this curriculum follows NU's reinforcement-learning course. Its syllabus
describes the subject as learning in which an agent *explicitly takes actions and interacts with the world*. Its three outcomes are to
distinguish RL from non-interactive machine learning, to understand the space of RL algorithms, and to implement them. Its plan runs:
multi-armed bandits, Markov decision processes, dynamic programming, Monte Carlo methods, temporal-difference learning and Q-learning,
then deep RL. This week covers the foundations, using David Silver's lectures 1–4, which the course provides.

## What is different about RL

| | supervised learning | reinforcement learning |
|:--|:--|:--|
| feedback | the correct answer for each example | a reward: how good, not what was right |
| timing | immediate | often delayed: a move pays off many steps later |
| data | fixed, independent examples | sequential; the agent's actions change what it sees next |

No one tells the agent the right action. It must try actions, see rewards and work out which choices led to them. Silver's examples
include flying stunt manoeuvres in a helicopter, playing backgammon and Atari games, and making a humanoid robot walk.

## The loop

```
          action A_t
   ┌──────────────────────┐
   │                      ▼
 AGENT                ENVIRONMENT
   ▲                      │
   └──────────────────────┘
      observation O_t+1, reward R_t+1
```

At each step t the agent receives an observation and a scalar reward, and chooses an action. The environment responds with the next
observation and reward.

**The reward hypothesis:** every goal can be described as maximising the expected cumulative reward. A reward is one number per step:
+1 for winning a game, −1 for every second a robot has not reached the goal, a negative reward for crashing. The agent's job is not to
get the biggest *next* reward. It is to get the most reward in total, so sometimes it must accept a worse reward now (a sacrifice in
chess) for more later.

## History and state

The **history** is everything so far: all observations, actions and rewards. It grows without limit, so the agent summarises it in a
**state**: whatever information it uses to choose the next action.

A state is **Markov** if the future depends only on the present state, not on how it was reached:

> P(next state | current state) = P(next state | the whole history).

A chess position is almost Markov: how the pieces got there mostly does not matter for the next move. Strictly, the state must
also record castling rights, en-passant chances and repeated positions, because the board alone does not show them. A single frame of a video game is not,
because it does not show which way the ball is moving; stacking the last few frames makes it closer to Markov. When the agent sees the
full environment state, the problem is a Markov decision process (lesson 4). When it sees only part (a poker player cannot see the other
hands), it is *partially observable* and must build its own state from the history.

## Inside an agent

An agent may have one or more of three parts:

- **Policy**: how it acts. A map from state to action, deterministic (a = π(s)) or stochastic (π(a | s), a probability for each action).
- **Value function**: a prediction of future reward from a state, used to judge states and choose between them.
- **Model**: the agent's prediction of what the environment will do next: the next state and the next reward.

These give the main kinds of agents:

| kind | has |
|:--|:--|
| value-based | a value function; the policy is implicit (pick the best-valued action) |
| policy-based | a policy, no value function |
| actor–critic | both |
| model-free | no model of the environment |
| model-based | a model, used to plan |

## Three pairs of problems

- **Learning vs planning.** In learning, the environment is unknown and the agent improves by interacting. In planning, a model is
  known and the agent computes a better policy without acting (lesson 5).
- **Exploration vs exploitation.** Exploiting uses what the agent knows to get reward now; exploring tries other actions to learn more.
  Silver's example: go to your favourite restaurant, or try a new one. Week 21's bandits are the purest form of this trade-off.
- **Prediction vs control.** Prediction evaluates a given policy (how good is it?). Control finds the best policy.

## Common mistakes

- Treating a reward as a label of the correct action.
- Maximising the immediate reward instead of the total.
- Assuming the observation is Markov when it hides information (velocity, other players' cards).
