---
id: w21-06-value-function-approximation
title: "Value function approximation: features, gradient updates and why tables do not scale"
week: 21
order: 6
minutes: 40
objectives:
  - explain why large problems need approximate value functions
  - write the gradient Monte Carlo and semi-gradient TD updates for a linear value function
  - compare a table, state aggregation and linear features on the same task
  - name the stability risks of approximation and the two DQN ideas that address them
sources:
  - {id: nu-ccrnflrl, scope: "Week 3/David Silver - REINFORCEMENT LEARNING/Lecture 6 - Value Function Approximation.pdf (introduction, incremental methods, gradient descent, linear value function approximation, feature vectors, table lookup features, incremental prediction algorithms, convergence, batch methods, experience replay, DQN)"}
verified: false
---
# Value function approximation: features, gradient updates and why tables do not scale

Every method so far kept one number per state (or per state–action pair). Silver's examples of real problem sizes: backgammon has about
10²⁰ states, Go about 10¹⁷⁰, and a helicopter's state is continuous. A table cannot even be stored, and most states are never visited, so
nothing could be learned about them. The fix is to **approximate**: v̂(s, w) ≈ v_π(s), with far fewer parameters w than states. Similar
states then share what is learned about each.

## Learning the weights by gradient descent

If the true values were known, we would minimise the squared error E[(v_π(S) − v̂(S, w))²] by stochastic gradient descent (week 10):

> w ← w + α ( v_π(S) − v̂(S, w) ) ∇_w v̂(S, w)

The true value is not known, so substitute a target, exactly as in weeks 20–21:

| method | target in place of v_π(S) |
|:--|:--|
| gradient Monte Carlo | the return G_t (unbiased, noisy) |
| semi-gradient TD(0) | R + γ v̂(S′, w) (biased, less noisy) |

TD is called *semi*-gradient because the target itself depends on w, and the update ignores that dependence.

## Linear value functions

Describe each state by a feature vector x(s) and let v̂(s, w) = x(s) · w. The gradient is just x(s), so the update becomes

> w ← w + α ( target − x(S) · w ) x(S)

Three feature choices show the range:

- **Table lookup:** x(s) is one-hot (a 1 in the position of s). This is the tabular method again, written as a linear function: one weight
  per state.
- **State aggregation:** group states; x(s) is one-hot over groups. One weight per group, shared by its states.
- **Hand-made features:** for example a bias of 1 and the state's position.

## One task, three feature sets

A random walk on 19 states, starting in the middle, with reward −1 off the left end and +1 off the right end. The true values rise in a
straight line from −0.9 to 0.9. Gradient Monte Carlo (exercise e1's code) for 3 000 episodes with α = 0.0005, RMS error averaged over
10 runs (seeds 0–9):

| features | weights | RMS error |
|:--|--:|--:|
| table (one-hot over 19 states) | 19 | 0.078 |
| aggregation into 5 groups | 5 | 0.141 |
| linear: bias + position (s − 9)/9 | 2 | 0.167 |

The best that 5 groups can do is a staircase: each weight at its group's average true value (−0.75, −0.35, 0.05, 0.45, 0.80). Even that
staircase has an RMS error of 0.108. No amount of training removes it, because 5 numbers cannot draw a sloping line through 19 states. This
is the *approximation error*.

The linear features can represent the true values *exactly* (weights 0 and 0.9), yet their error is the largest in the table. In the seed-0
run the learned weights were 0.40 and 0.90: the slope is right, but the bias has wandered far from 0. This is *estimation noise*. Every
step updates the same two weights towards a noisy ±1 return, and a constant step size keeps them jittering. With α = 0.0001 the linear
error falls to 0.066, while aggregation never gets below 0.108. A decaying step size would shrink the noise further.
Choosing features is choosing which errors are possible at all; choosing the step size and the amount of data decides how close you get.

## When approximation goes wrong

Silver's convergence table has a warning: for prediction, Monte Carlo with linear features converges, and TD with linear features converges
when learning on-policy. Off-policy TD, or TD with non-linear approximators such as neural networks, can diverge. Sutton and Barto later
called the combination of function approximation, bootstrapping and off-policy learning the "deadly triad".

**DQN** (Deep Q-Networks, which the syllabus covers in week 11 of the course) made Q-learning with a neural network work on Atari games with
two ideas from this lecture:

- **Experience replay:** store transitions (s, a, r, s′) and train on random mini-batches from the store. Consecutive steps are strongly
  correlated; random sampling breaks the correlation and reuses each experience many times.
- **Fixed Q-targets:** compute the targets r + γ max Q(s′, a′; w⁻) with an older copy w⁻ of the weights, updated only every few thousand
  steps, so the target does not move with every update.

## Common mistakes

- Expecting more training to fix approximation error; only better features (or more parameters) can.
- Features on very different scales with a single step size (week 18's scaling lesson applies here too).
- Assuming that a TD method that converges with a table also converges with any approximator.
