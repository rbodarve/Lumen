---
id: w20-03-markov-reward-processes
title: "Markov chains and reward processes: returns, discounting and the Bellman equation"
week: 20
order: 3
minutes: 40
objectives:
  - describe a Markov chain with a transition matrix and sample episodes from it
  - compute a discounted return and explain what γ does
  - write the Bellman equation for a Markov reward process
  - solve for all state values with one linear solve
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 2 - Markov Decision Processes.pdf (Markov processes, student Markov chain, Markov reward processes, return, discount, value function, Bellman equation for MRPs)"}
verified: false
---
# Markov chains and reward processes: returns, discounting and the Bellman equation

Silver builds the MDP in three steps: a Markov chain (states and transitions), a Markov reward process (add rewards) and a Markov
decision process (add actions, lesson 4). This lesson takes the first two, using his student example.

## The student Markov chain

A student moves between seven states each hour:

```
 Class1 ──0.5──► Class2 ──0.8──► Class3 ──0.6──► Pass ──1.0──► Sleep (terminal)
   │  ▲             │               │
  0.5 0.1          0.2             0.4
   ▼  │             ▼               ▼
 Facebook ⟲0.9    Sleep            Pub ──0.2──► Class1
                                    ├──0.4──► Class2
                                    └──0.4──► Class3
```

The **transition matrix** P has one row per state: row s holds P(s' | s), and each row sums to 1. Because the next state depends only on
the current one, this is a Markov chain. Sampling from it gives episodes such as C1 C2 C3 Pass Sleep, or C1 FB FB C1 C2 Sleep.

## Adding rewards: the return

A Markov reward process gives a reward for each state: −2 for each class, +10 for Pass, +1 for the Pub, −1 for Facebook, 0 for Sleep.
The **return** from time t is the discounted sum of future rewards:

> G_t = R_{t+1} + γ R_{t+2} + γ² R_{t+3} + ...

The discount γ is between 0 and 1. For the episode C1 C2 C3 Pass Sleep with γ = 1/2:

> G = −2 + (−2)(1/2) + (−2)(1/4) + 10 (1/8) = −2 − 1 − 0.5 + 1.25 = **−2.25**

Why discount? Silver gives several reasons: it keeps returns finite in endless processes, it expresses uncertainty about the far future,
and people and animals prefer reward sooner. γ = 0 makes the agent short-sighted (only the next reward counts); γ near 1 makes it
far-sighted. When every episode is sure to end, γ = 1 is allowed.

## The value of a state

The **value** v(s) is the expected return starting from s: v(s) = E[G_t | S_t = s] (lesson 2). It averages over all the episodes that
could unfold from s. Solving the student MRP for three discounts:

| state | γ = 0 | γ = 0.9 | γ = 1 |
|:--|--:|--:|--:|
| Class 1 | −2 | −5.0 | −12.5 |
| Class 2 | −2 | 0.9 | 1.5 |
| Class 3 | −2 | 4.1 | 4.3 |
| Pass | 10 | 10 | 10 |
| Pub | 1 | 1.9 | 0.8 |
| Facebook | −1 | −7.6 | −22.5 |

With γ = 0 each value is just the state's own reward. With γ = 1, Facebook is the worst state by far: the student stays there for 10
hours on average (it is left with probability 0.1 each hour) and then faces the whole course. Silver's slides round these to −13, 1.5,
4.3, 10, 0.8 and −23.

## The Bellman equation

The return splits into the next reward plus the discounted return from the next state: G_t = R_{t+1} + γ G_{t+1}. Taking expectations:

> v(s) = R(s) + γ Σ_{s'} P(s' | s) v(s')

The value of a state is its reward plus the discounted average value of where you go next. Check it for Class 3 with γ = 1:
−2 + 0.6 · 10 + 0.4 · 0.8 = 4.32. In matrix form, v = R + γPv, so

> v = (I − γP)⁻¹ R

```python
v = np.linalg.solve(np.eye(n) - gamma * P, R)   # needs γ < 1; with γ = 1, drop the terminal states first (exercise e2)
```

This direct solve costs about n³ operations: fine for seven states, impossible for millions. Lesson 5's dynamic programming and
lesson 6's sampling methods solve the same equation for large problems.

## Common mistakes

- Rows of P that do not sum to 1.
- Discounting the first reward: G_t starts with R_{t+1} undiscounted.
- Using γ = 1 in a process that might never end.
- Including a terminal state in the linear solve without fixing its value at 0.
