---
id: w22-01-gridworld-notebook-audit
title: "Auditing the gridworld notebooks: what the code really learns"
week: 22
order: 1
minutes: 40
objectives:
  - describe the 3 × 4 gridworld MDP used in the course notebooks
  - identify which algorithm the notebook's update really is, and why it is not value iteration
  - explain why an undiscounted backward update can trap a greedy agent
  - find the tuple bug that disables the lose states in the 15 × 20 notebook
sources:
  - {id: nu-ccrnflrl, scope: "Week 7/Module 4 - MDP/MDP_GridWorldOrig.ipynb (State and Agent classes, chooseAction, play, TO DO list)"}
  - {id: nu-ccrnflrl, scope: "Week 7/MDP_GridWorld.ipynb (15 × 20 board, LOSE_STATE)"}
  - {id: nu-ccrnflrl, scope: "Week 7/MDP_GridWorld_300037_Variation_2.ipynb (lose states as a list)"}
  - {id: nu-ccrnflrl, scope: "Week 7/Module 4 - Markov Decision Process (MDP).pdf and Module 5 - Dynamic Programming, Policy Evaluation.pdf (value iteration)"}
verified: false
---
# Auditing the gridworld notebooks: what the code really learns

Week 20 solved small MDPs exactly. This lesson reads the course's gridworld notebooks the way a reviewer would: what does the code **actually** compute, and does it match its headings?

## The environment

```
        col 0   col 1   col 2   col 3
row 0 |   .   |   .   |   .   |  WIN +1 |
row 1 |   .   | WALL  |   .   | LOSE −1 |
row 2 | START |   .   |   .   |   .     |
```

- Four actions: up, down, left, right. Moves are deterministic.
- A move into the wall or off the board leaves the agent where it is.
- Reaching WIN gives +1 and LOSE gives −1; both end the episode. Every other step gives 0.

## What the update really is

The notebook heads its agent "Value Iteration using State Value Function". The agent does something else:

1. Play one whole episode with an ε-greedy policy (`exp_rate = 0.3`), recording each state it enters.
2. At the end, set the terminal state's value to the reward.
3. Walk the trace **backwards**. Each state moves 20% of the way (`lr = 0.2`) towards the value just computed for the state after it.

```python
for s in reversed(self.states):
    reward = self.state_values[s] + self.lr * (reward - self.state_values[s])
    self.state_values[s] = round(reward, 3)
```

Value iteration is a different algorithm. It sweeps **every** state, uses the known model and takes a **max** over actions (week 20, lesson 5). The notebook's agent uses no model, updates only the states it visited, and learns from sampled episodes. It is a model-free prediction method with a constant step size, closer to week 20's Monte Carlo and TD updates than to dynamic programming.

## No discount, so "will I win?" replaces "how soon?"

The update has no γ. A state that eventually leads to WIN drifts towards +1, however long the path. I re-ran the notebook's own code with `np.random.seed(0)` added at the top (the notebook seeds nothing, so without that line your numbers
will differ):

| after | row 0 | row 1 | row 2 |
|---|---|---|---|
| 3 episodes | 0.026, 0.104, 0.36, 1 | 0.008, —, 0, −1 | 0.001, −0.008, −0.04, −0.2 |
| 50 episodes | 0.909, 0.954, 0.982, 1 | 0.867, —, 0.341, −1 | 0.788, 0.572, 0.192, −0.2 |

For comparison, real value iteration with γ = 0.9 gives values that shrink with distance from the goal:

```
0.81   0.9    1      ·
0.729  ·      0.9    ·
0.656  0.729  0.81   0.729
```

## The trap this creates

Values update only at the end of an episode. During an episode, greedy moves follow a frozen table. In the same seeded run, before episode 458 the table had V(1, 0) = 0.992, a little more than its neighbours (0, 0) = 0.990 and (2, 0) = 0.983. From (1, 0), the best-looking "move" was to bump into the wall and stay put.

- Only a random exploratory step could escape, and the next greedy step led straight back.
- Episode 458 lasted 8 296 steps, 6 819 of them in (1, 0).
- Most episodes were short (median 7 steps), but 41 of the 500 took more than 100 steps.
- A discount fixes this: with γ < 1, standing still can never look better than moving closer to the goal.

## Two quirks in `chooseAction`

```python
mx_nxt_reward = 0
action = ""
for a in self.actions:
    nxt_reward = self.state_values[self.State.nxtPosition(a)]
    if nxt_reward >= mx_nxt_reward:
        action = a
        mx_nxt_reward = nxt_reward
```

1. **Ties go to the last action.** With `>=`, an all-zero table always picks "right".
2. **All-negative neighbours leave `action = ""`.** `nxtPosition` treats any unknown action as "right", so the agent moves right without having chosen it.

The `init_reward` array at the top is never used either: the line that would use it is commented out.

## The 15 × 20 notebook: lose states that never fire

The larger board writes its lose states like this:

```python
LOSE_STATE = (14, 0), (0, 11), (5, 7)   # shortened; the notebook lists 12
print((14, 0) == LOSE_STATE)   # False: compares a pair with a tuple of pairs
print((14, 0) in LOSE_STATE)   # True
```

The code tests `self.state == LOSE_STATE`, so the test is **always False**. Lose states never end an episode and never give −1. The board looks dangerous but has no danger at all. The Variation 2 notebook stores the lose states in a list and tests with `in`, which works.

## Doing the TO DO list properly

The notebook asks you to enlarge the board 5×, add lose states, move the win state far away and try other exploration rates. Before you do:

1. Fix the membership test (`in`, not `==`).
2. Add a discount, or switch to Q-learning (lesson 3).
3. Seed a `numpy.random.Generator`, so each experiment can be repeated.
4. Compare against value iteration, which is cheap on boards this size.

> **Takeaway:** a heading is a claim, not proof. Read the update line, then check its numbers against an algorithm you trust.
