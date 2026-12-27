---
id: w21-05-q-learning-cliff
title: "Model-free control, part 2: Q-learning, off-policy learning and the cliff"
week: 21
order: 5
minutes: 40
objectives:
  - write the Q-learning update and explain why it is off-policy
  - compare SARSA and Q-learning on the cliff-walking task
  - explain why the "optimal" learner earns less reward while it explores
  - relate the two algorithms to the Bellman expectation and optimality equations
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 5 - Model Free Control.pdf (off-policy learning, Q-learning, cliff walking example, relationship between DP and TD)"}
  - {id: nu-ccrnflrl, scope: "Week 3/Module 1.2 - Intro to RL Concepts.pdf (sequential decision making, sacrificing immediate reward)"}
verified: false
---
# Model-free control, part 2: Q-learning, off-policy learning and the cliff

## Q-learning

Q-learning changes one thing in SARSA's target: instead of the action the agent will actually take next, it uses the **best** next action:

> Q(S, A) ← Q(S, A) + α [ R + γ max_{a′} Q(S′, a′) − Q(S, A) ]

The agent still *behaves* ε-greedily, so it keeps exploring. But its target describes what would happen if it acted greedily from S′ on.
It learns about the greedy policy (the **target policy**) while following the ε-greedy one (the **behaviour policy**). That is
**off-policy** learning. Q-learning converges to q* (under the usual step-size and exploration conditions), whatever exploratory behaviour
generated the data.

| | SARSA | Q-learning |
|:--|:--|:--|
| target | R + γ Q(S′, A′), A′ from ε-greedy | R + γ max_a′ Q(S′, a′) |
| learns the value of | the ε-greedy policy it follows | the greedy policy |
| type | on-policy | off-policy |
| sample version of | Bellman expectation equation | Bellman optimality equation |

## Cliff walking

Silver's example: a 4 × 12 grid. Start in the bottom-left corner, goal in the bottom-right. The ten squares between them on the bottom row
are a cliff: stepping in costs −100 and sends you back to the start. Every other step costs −1. Both agents use ε = 0.1, α = 0.5, γ = 1 and
500 episodes; results over 20 runs (exercise e1's code, seeds 0–19):

| | SARSA | Q-learning |
|:--|:--|:--|
| average reward per episode, last 100 episodes (while exploring) | **−26.3** | −53.2 |
| greedy route after training | 17 steps along the top row (14 of 20 runs; 19 steps in 1, loops in 5) | 13 steps along the cliff edge (20 of 20 runs) |

```
row 0  . . . . . . . . . . . .    ← SARSA's route: up to the top, across, down
row 1  . . . . . . . . . . . .
row 2  . . . . . . . . . . . .    ← Q-learning's route: right next to the cliff
row 3  S C C C C C C C C C C G
```

Q-learning finds the shortest path, 13 steps: the optimal policy. But while it trains, its ε-greedy behaviour takes a random step 10% of the
time, and next to the cliff a random step down costs −100. SARSA's values include those random steps (it is on-policy), so it learns that
the edge is dangerous *for an agent that sometimes slips* and takes the safe top row. As a result, SARSA earns about twice as much reward per
episode during training.

Which is right depends on what you deploy. If the final agent will act greedily, Q-learning's route is better. If it will keep exploring (or
the world is slippery), SARSA's caution is the better policy. Decaying ε to zero makes both converge to the optimal route.

SARSA's greedy route was not always clean: in 5 of the 20 runs the purely greedy policy read from its Q table went round in circles. With a
constant α = 0.5, SARSA's values keep moving with every random slip, so a few states can end up pointing at each other. A decaying α or ε
fixes this; it is a reminder to check the extracted policy, not only the learning curve.

## DP and TD, side by side

Silver's summary connects the algorithms to week 20:

| Bellman equation | full backup (DP, needs the model) | sample backup (TD, model-free) |
|:--|:--|:--|
| expectation, for q_π | policy evaluation | SARSA |
| optimality, for q* | value iteration | Q-learning |

## Common mistakes

- Judging Q-learning by its reward during exploration: it is learning a policy it does not follow.
- Using the greedy action as A′ and calling it SARSA.
- Forgetting the terminal case: the target is R when S′ is terminal, with no max.
