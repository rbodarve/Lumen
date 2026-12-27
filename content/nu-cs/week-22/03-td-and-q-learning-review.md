---
id: w22-03-td-and-q-learning-review
title: "Temporal difference and Q-learning: the module, corrected and applied"
week: 22
order: 3
minutes: 40
objectives:
  - contrast Monte Carlo and TD updates on the driving-home example
  - state the correct definitions of behaviour and target policies
  - apply tabular Q-learning to the course gridworld and compare with value iteration
  - explain why rarely visited states converge last
sources:
  - {id: nu-ccrnflrl, scope: "Week 8/Module 7 - Q Learning.pdf (TD vs MC, advantages of TD, driving home, types of policies, Q-learning table)"}
  - {id: nu-ccrnflrl, scope: "Week 7/Module 4 - MDP/MDP_GridWorldOrig.ipynb (environment reused)"}
  - {id: nu-ccrnflrl, scope: "Week 6/Module 3 - Multi Arm Bandit Final/main.py (final bandit run)"}
verified: false
---
# Temporal difference and Q-learning: the module, corrected and applied

Module 7 closes the RL course with temporal-difference (TD) learning and Q-learning. Week 20 (lesson 6) and week 21 (lesson 5) already covered the algorithms. This lesson does three things: works the module's driving-home example, fixes one swapped definition, and repairs lesson 1's gridworld with Q-learning.

## TD in one sentence

Monte Carlo waits for the end of an episode and moves each estimate towards the **actual return**. TD moves each estimate towards **the next estimate** after one step: it learns "a guess from a guess" (bootstrapping). The module lists TD's practical advantages: it learns online, from incomplete episodes, without a model, and it usually converges faster than constant-α Monte Carlo.

## The driving-home example

The module shows Sutton and Barto's driving-home example (Example 6.1 in their 2018 book). You predict your total travel time at each stage of the trip. The trip actually takes 43 minutes.

| stage | minutes so far | predicted minutes left | predicted total |
|---|---|---|---|
| leave office | 0 | 30 | 30 |
| reach car, it is raining | 5 | 35 | 40 |
| exit highway | 20 | 15 | 35 |
| stuck behind a truck | 30 | 10 | 40 |
| enter home street | 40 | 3 | 43 |
| arrive home | 43 | 0 | 43 |

With step size 1, how much does each prediction change?

- **Monte Carlo:** every prediction moves to the final 43: changes of +13, +3, +8, +3, 0.
- **TD:** each prediction moves to the next stage's prediction: changes of +10, −5, +5, +3, 0.

TD can update while still driving. It also reacts to new information at once: when the highway turned out fast, TD lowered the "reach car" estimate by 5, even though the trip still ended late.

## A swapped definition in the module

The module's "Types of Policies" slide says that the behaviour policy is the one the agent is trying to learn, and that the target policy is the one used to select actions. **That is backwards.** The standard definitions (Sutton and Barto, chapter 5) are:

- **Target policy:** the policy whose values the agent is learning. In Q-learning it is the greedy policy.
- **Behaviour policy:** the policy that actually chooses actions and generates the data. In Q-learning it is ε-greedy.

Learning is **on-policy** when the two are the same (SARSA) and **off-policy** when they differ (Q-learning). Memory aid: you *behave* one way, and you *aim* (target) at another.

## Repairing the gridworld with Q-learning

Lesson 1's notebook agent had no discount and no action values. Tabular Q-learning on the same 3 × 4 grid fixes both. Settings: γ = 0.9, α = 0.5, ε = 0.3, Q initialised to zero, ties broken at random.

```python
target = r + (0 if done else gamma * Q[next_state].max())
Q[state][action] += alpha * (target - Q[state][action])
```

The greedy values maxₐ Q(s, a) from exercise e2's code (seed 0):

| | row 0 | row 1 | row 2 |
|---|---|---|---|
| after 50 episodes | 0.81, 0.9, 1.0 | 0.729, –, 0.893 | 0.656, 0, 0.354, 0 |
| after 500 episodes | 0.81, 0.9, 1.0 | 0.729, –, 0.9 | 0.656, 0.729, 0.81, 0.364 |
| value iteration | 0.81, 0.9, 1.0 | 0.729, –, 0.9 | 0.656, 0.729, 0.81, 0.729 |

What the table shows:

1. **The main route converges first.** After only 50 episodes, the path start → up → up → right → right → right already has exact values.
2. **Rarely visited states lag.** The corner (2, 3) sits next to LOSE and off the main route. After 500 episodes it is still at 0.364, against the true 0.729. Q-learning only converges where the behaviour policy keeps visiting.
3. **No trap.** With γ < 1, a step that stays put is worth γ·V(s) < V(s), so standing still never wins.

## The final bandit run

The bandit `main.py` in the Week 6 "Final" folder runs two solvers: `EpsilonGreedy(b, 0)`, labelled "Full-exploitation", and `EpsilonGreedy(b, 1)`, labelled "Full-exploration". The second label is accurate: with ε = 1 every pull is random. The first is the issue week 21 (lesson 3) found in the draft, still present. `EpsilonGreedy` starts its estimates at `init_proba=1.0`, so ε = 0 gives *optimistic* greedy, which tries every arm early. Plain greedy needs `init_proba=0`.

> **Takeaway:** TD learns from the next guess, Q-learning targets the greedy policy while behaving ε-greedily, and its values converge only where the agent actually goes.
