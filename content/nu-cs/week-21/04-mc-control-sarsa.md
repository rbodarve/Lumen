---
id: w21-04-mc-control-sarsa
title: "Model-free control, part 1: ε-greedy improvement, Monte Carlo control and SARSA"
week: 21
order: 4
minutes: 40
objectives:
  - explain why model-free control learns action values q(s, a) instead of v(s)
  - write the ε-greedy policy's action probabilities and state the GLIE conditions
  - describe Monte Carlo control as generalised policy iteration
  - write the SARSA update and say what "on-policy" means
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 5 - Model Free Control.pdf (introduction, on-policy Monte-Carlo control, ε-greedy exploration, GLIE, on-policy temporal-difference learning, Sarsa)"}
verified: false
---
# Model-free control, part 1: ε-greedy improvement, Monte Carlo control and SARSA

Week 20 ended with **prediction**: estimating v_π without a model. **Control** asks for the best policy. Silver builds it from the same
loop as policy iteration (week 20, lesson 5): evaluate, improve, repeat. Two changes make it work without a model.

## Change 1: learn q, not v

Improving a policy greedily from v needs the model: to pick the best action from v you must know where each action leads,
max_a [R(s, a) + γ Σ P(s'|s, a) v(s')]. From action values it does not: the greedy action is simply arg max_a Q(s, a). So model-free control
estimates Q(s, a).

## Change 2: keep exploring

If the policy becomes fully greedy, it stops trying other actions and their Q values are never corrected (lesson 1's locked-in greedy
bandit, now in every state). So the improvement step makes the policy **ε-greedy**: with m actions,

> π(a | s) = ε/m + 1 − ε   for the greedy action;   ε/m   for each other action.

With m = 4 and ε = 0.1, the greedy action has probability 0.925 and each other action 0.025. Silver proves that an ε-greedy policy built
from q_π is at least as good as π: the policy improvement theorem still holds.

**GLIE** (greedy in the limit with infinite exploration) names the two conditions for convergence to the optimal policy: every state–action
pair is tried infinitely often, and the policy becomes greedy in the limit. Decaying ε as ε_k = 1/k, where k counts episodes, satisfies both.

## Monte Carlo control

```
repeat for each episode k:
    play one episode with the ε-greedy policy from Q
    for each (s, a) visited: N(s,a) += 1;  Q(s,a) += (G − Q(s,a)) / N(s,a)      ← evaluation (one episode only)
    ε ← 1/k;  policy ← ε-greedy(Q)                                               ← improvement
```

This is **generalised policy iteration**: evaluation is never run to convergence; after each episode the policy is improved a little. GLIE
Monte Carlo control converges to q*.

## SARSA: TD instead of MC

Replace the full return with week 20's TD target, using the next state *and the next action actually chosen*:

> Q(S, A) ← Q(S, A) + α [ R + γ Q(S′, A′) − Q(S, A) ]

The name lists the five things one update uses: **S, A, R, S′, A′**. The loop:

```
choose A from S with ε-greedy(Q)
repeat each step:
    take A, observe R, S′
    choose A′ from S′ with ε-greedy(Q)
    Q(S, A) += α [R + γ Q(S′, A′) − Q(S, A)]          (target is R if S′ is terminal)
    S, A ← S′, A′
```

SARSA updates after every step, so it learns during an episode and works on tasks that never end. Silver's windy gridworld shows the effect:
after a slow start, the episodes get much shorter as SARSA finds the route.

## On-policy

SARSA is **on-policy**: it learns the value of the policy it is actually following, exploration included. Its target uses A′, which was
picked ε-greedily, so its Q values account for the occasional random step. Lesson 5 shows why that matters next to a cliff, and how
Q-learning learns about a different policy than the one it follows.

## Common mistakes

- Improving greedily from V without a model.
- Making the policy fully greedy and expecting it to keep learning.
- Choosing A′ greedily in SARSA. Then it is no longer SARSA (it becomes Q-learning-like): A′ must be the action you will actually take.
