---
id: w20-05-dynamic-programming
title: "Planning by dynamic programming: policy evaluation, policy iteration and value iteration"
week: 20
order: 5
minutes: 45
objectives:
  - evaluate a policy by iterating the Bellman expectation equation on the small gridworld
  - improve a policy by acting greedily on its values
  - describe policy iteration and why it converges
  - run value iteration and explain how it differs from policy iteration
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 3 - Planning by Dynamic Programming.pdf (introduction, policy evaluation, small gridworld, policy iteration, value iteration, synchronous DP algorithms)"}
verified: false
---
# Planning by dynamic programming: policy evaluation, policy iteration and value iteration

Dynamic programming (DP) solves an MDP when the model is **known**: the transition probabilities and rewards. It is planning, not
learning (lesson 1). It works because the Bellman equations break the problem into overlapping subproblems: each state's value is built
from its neighbours' values.

## The small gridworld

Silver's example: a 4 × 4 grid. The top-left and bottom-right squares are terminal. Every move costs −1. Moving off the grid leaves you
where you are. γ = 1. The policy to evaluate is the random walk: each of the four directions with probability 1/4.

## Iterative policy evaluation

Start with v = 0 everywhere and repeatedly apply the Bellman expectation equation to every state (a **sweep**):

> v_{k+1}(s) = Σ_a π(a|s) [ R(s, a) + γ Σ_{s'} P(s'|s, a) v_k(s') ]

```
k = 1                     k = 2                      k = 3                      converged (k → ∞)
 0.0 -1.0 -1.0 -1.0        0.0 -1.8 -2.0 -2.0         0.0 -2.4 -2.9 -3.0         0  -14  -20  -22
-1.0 -1.0 -1.0 -1.0       -1.8 -2.0 -2.0 -2.0        -2.4 -2.9 -3.0 -2.9       -14  -18  -20  -20
-1.0 -1.0 -1.0 -1.0       -2.0 -2.0 -2.0 -1.8        -2.9 -3.0 -2.9 -2.4       -20  -20  -18  -14
-1.0 -1.0 -1.0  0.0       -2.0 -2.0 -1.8  0.0        -3.0 -2.9 -2.4  0.0       -22  -20  -14    0
```

The converged values are the expected number of moves (negated) a random walker needs to reach a corner: from the square next to a corner
it takes 14 moves on average; from the far corners, 22. Reaching a change below 10⁻¹⁰ took 426 sweeps.

## Policy improvement

Values tell you how good a policy is. They also tell you how to do better: in each state, choose the action that leads to the best
next-state value (act greedily on v_π). The **policy improvement theorem** guarantees that the greedy policy is at least as good as π in
every state.

In the gridworld, the greedy policy computed from v_k is already optimal at k = 3: move towards the nearest corner. The values at k = 3
are far from converged, but their *order* is already right. You rarely need exact values to find a good policy.

## Policy iteration

```
π₀ ──evaluate──► v_π₀ ──greedy──► π₁ ──evaluate──► v_π₁ ──greedy──► π₂ ... until the policy stops changing
```

Each round gives a policy at least as good as the last, and a finite MDP has finitely many deterministic policies, so policy iteration
stops at an optimal policy. Evaluation does not have to run to convergence: a few sweeps per round ("modified policy iteration") often
suffice, as the k = 3 result suggests.

## Value iteration

Take that idea to the limit: one sweep of evaluation, combined with the greedy step, every time. That is one sweep of the Bellman
**optimality** equation:

> v_{k+1}(s) = max_a [ R(s, a) + γ Σ_{s'} P(s'|s, a) v_k(s') ]

On the gridworld, value iteration reaches v* after 3 sweeps (a 4th sweep confirms that nothing changes). v* is the negated number of steps to the nearest corner.

```
 0 -1 -2 -3
-1 -2 -3 -2
-2 -3 -2 -1
-3 -2 -1  0
```

Value iteration has no explicit policy while it runs; the intermediate values may not belong to any policy. Read the policy at the end
by acting greedily.

| algorithm | Bellman equation used | solves |
|:--|:--|:--|
| iterative policy evaluation | expectation | prediction |
| policy iteration | expectation + greedy improvement | control |
| value iteration | optimality | control |

## The cost

One sweep touches every state and, for each, every action and next state: about |S|² |A| operations. Fine for thousands of states,
hopeless for the board positions of chess or Go. DP also needs the model. The next lessons drop that requirement: they learn from
sampled experience instead.

## Common mistakes

- Updating some states with new values and others with old ones without meaning to (in-place sweeps are allowed, but be aware they
  change the numbers you see at each k).
- Running evaluation to full convergence inside every round of policy iteration when a few sweeps would do.
- Expecting value iteration's intermediate values to describe a real policy.
