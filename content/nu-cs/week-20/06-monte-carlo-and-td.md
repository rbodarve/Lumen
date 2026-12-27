---
id: w20-06-monte-carlo-and-td
title: "Model-free prediction: Monte Carlo and temporal-difference learning"
week: 20
order: 6
minutes: 45
objectives:
  - estimate state values from complete episodes with first-visit Monte Carlo
  - write the incremental-mean update and the constant-α version
  - update values after every step with TD(0) by bootstrapping
  - compare MC and TD on the random walk and on Silver's A/B example
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 4 - Model Free Prediction (Monte Carlo and TD).pdf (Monte Carlo learning, first-visit and every-visit MC, incremental mean, temporal-difference learning, random walk example, AB example, bootstrapping and sampling)"}
verified: false
---
# Model-free prediction: Monte Carlo and temporal-difference learning

Dynamic programming needed the model. Now the agent knows nothing about the transitions or rewards; it can only act and observe. The
task in this lesson is **prediction**: estimate v_π for a given policy from experience. Control follows in week 21.

## Monte Carlo: average the returns

v_π(s) is the expected return from s (lesson 2). So play many episodes with π, record the return that followed each visit to s, and
average. By the law of large numbers the average approaches v_π(s).

- **First-visit MC:** in each episode, use only the return after the *first* visit to s.
- **Every-visit MC:** use the return after every visit.

Both converge. MC needs **complete episodes**: the return is known only when the episode ends.

The average can be updated one return at a time. After the k-th return G for state s:

> V(s) ← V(s) + (1/k) (G − V(s))

Replace 1/k with a constant α and the estimate follows recent returns more closely, which helps when the problem changes over time:

> V(s) ← V(s) + α (G − V(s))

The pattern "estimate ← estimate + step size × (target − estimate)" appears in every RL algorithm from here on.

## Temporal difference: learn from a guess

TD(0) does not wait for the end of the episode. After one step from s to s' with reward R, it uses R plus its *current estimate* of the
rest:

> V(s) ← V(s) + α ( R + γ V(s') − V(s) )

R + γV(s') is the **TD target**; the difference to V(s) is the **TD error**. Updating a guess towards another guess is called
**bootstrapping**. Silver's driving example: you predict 30 minutes home; it is raining when you reach the car, and later you are stuck
behind a truck, so you revise the prediction at each landmark (40, 35, 40, 43 minutes in total), long before you arrive. MC would wait until you are home.

## The random walk

Silver's comparison: five states A–E in a row, start in the middle, step left or right with equal probability; the episode ends off either
end, with reward 1 only off the right end. The true values are 1/6, 2/6, 3/6, 4/6 and 5/6. Starting all estimates at 0.5, after 100
episodes (RMS error averaged over 100 runs; a different random seed moves each number by up to about 0.005):

| method | α | RMS error after 100 episodes |
|:--|--:|--:|
| TD(0) | 0.05 | **0.038** |
| TD(0) | 0.1 | 0.056 |
| MC | 0.01 | 0.099 |
| MC | 0.02 | 0.083 |
| MC | 0.04 | 0.105 |

TD's best is less than half MC's best error here. TD learns from every step and its target depends on one random transition; MC's target
is a whole episode's random return, which has much more variance.

## The A/B example: what each method assumes

Eight episodes: A → B with rewards 0, 0 once; then B alone six times with reward 1, and once with reward 0.

- Both methods give V(B) = 6/8 = 0.75.
- **MC** gives V(A) = 0: the only return ever seen from A was 0.
- **TD**, run on these episodes until it settles, gives V(A) = 0 + V(B) = 0.75: from A you always went to B, and B is worth 0.75.

MC fits the returns it saw. TD fits the most likely Markov model of the data and gives the values of that model. If the problem is
Markov, TD uses that structure and usually learns faster. If it is not, MC's lack of assumptions can be safer.

## Summary

| | DP | MC | TD |
|:--|:--|:--|:--|
| needs a model | yes | no | no |
| bootstraps (uses estimates) | yes | no | yes |
| samples experience | no | yes | yes |
| needs complete episodes | — | yes | no |
| target's bias / variance | — | unbiased, high variance | biased, low variance |

## Common mistakes

- Using MC on a task that never ends: there is no return to average.
- Forgetting that the TD target for a terminal next state is just R.
- Comparing MC and TD with the same α: their best step sizes differ.
