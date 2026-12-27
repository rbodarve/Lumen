---
id: w20-04-markov-decision-processes
title: "Markov decision processes: policies, action values and the Bellman optimality equation"
week: 20
order: 4
minutes: 45
objectives:
  - define an MDP and a stochastic policy
  - relate the state value v_π and the action value q_π
  - write the Bellman expectation equations and evaluate the student MDP under a random policy
  - write the Bellman optimality equation and read the optimal policy from q*
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 2 - Markov Decision Processes.pdf (Markov decision processes, policies, value functions, Bellman expectation equation, optimal value functions, Bellman optimality equation)"}
verified: false
---
# Markov decision processes: policies, action values and the Bellman optimality equation

An MDP adds **actions** to the reward process. Now the agent's choices change where it goes. An MDP has states S, actions A, transition
probabilities P(s' | s, a), rewards R(s, a) and a discount γ.

## The student MDP

Silver turns the student chain into decisions. In each class the student chooses; only the Pub is still random:

| state | action → result (reward) |
|:--|:--|
| Facebook | facebook → Facebook (−1); quit → Class 1 (0) |
| Class 1 | facebook → Facebook (−1); study → Class 2 (−2) |
| Class 2 | sleep → Sleep (0); study → Class 3 (−2) |
| Class 3 | study → Sleep (+10, the exam passed); pub → Class 1 / 2 / 3 with probability 0.2 / 0.4 / 0.4 (+1) |
| Sleep | terminal |

## Policies and two kinds of value

A **policy** π(a | s) gives the probability of each action in each state. Fix a policy and the MDP becomes an MRP again, so values exist:

- **State value** v_π(s): expected return from s, following π.
- **Action value** q_π(s, a): expected return from s if you first take action a, then follow π.

They are linked both ways:

```
v_π(s)    = Σ_a π(a|s) q_π(s, a)                              average over actions
q_π(s, a) = R(s, a) + γ Σ_{s'} P(s'|s, a) v_π(s')               one step, then the next state's value
```

Substituting one into the other gives the **Bellman expectation equation**:

> v_π(s) = Σ_a π(a|s) [ R(s, a) + γ Σ_{s'} P(s'|s, a) v_π(s') ]

## The random student

Let the student pick each available action with probability 1/2, with γ = 1. Solving the Bellman expectation equation gives:

| state | v_π |
|:--|--:|
| Facebook | −2.3 |
| Class 1 | −1.3 |
| Class 2 | 2.7 |
| Class 3 | 7.4 |

Check Class 3: ½ (10) + ½ [1 + 0.2 (−1.3) + 0.4 (2.7) + 0.4 (7.4)] ≈ 5 + 2.4 = 7.4. The equation holds in every state at once; lesson 5
shows how to find the solution by repeated sweeps instead of a matrix inverse.

## The best possible values

The **optimal value** v*(s) is the largest value any policy can reach from s; q*(s, a) likewise. They satisfy the **Bellman optimality
equation**, which replaces the average over actions with a maximum:

> v*(s) = max_a [ R(s, a) + γ Σ_{s'} P(s'|s, a) v*(s') ]
> q*(s, a) = R(s, a) + γ Σ_{s'} P(s'|s, a) max_{a'} q*(s', a')

For the student, with γ = 1:

| state | v* | q* for each action |
|:--|--:|:--|
| Facebook | 6 | facebook 5, **quit 6** |
| Class 1 | 6 | facebook 5, **study 6** |
| Class 2 | 8 | sleep 0, **study 8** |
| Class 3 | 10 | **study 10**, pub 9.4 |

Once q* is known, the optimal policy is simply: in each state take the action with the largest q*. Here: quit Facebook, study in every
class. Going to the Pub from Class 3 is worth 9.4, close but worse than studying (10). Silver's slide prints 8.4 for this q*, but
1 + 0.2 · 6 + 0.4 · 8 + 0.4 · 10 = 9.4; the slide drops the Pub's +1 reward. There is always at least one deterministic optimal
policy in an MDP.

## Why the optimality equation is harder

The expectation equation is linear: one linear solve gives v_π. The max makes the optimality equation non-linear, so there is no
closed-form solution in general. It is solved iteratively: value iteration and policy iteration (lesson 5) when the model is known,
and Q-learning and SARSA (week 21) when it is not.

## Common mistakes

- Confusing v_π (follow π from the start) with q_π (take a first, then follow π).
- Using an average over actions in the optimality equation, or a max in the expectation equation.
- Reading the optimal policy from v* without the model. With q*, no model is needed: just take the arg max.
