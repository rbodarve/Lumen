---
id: w21-03-auditing-bandit-code
title: "Auditing the course's bandit code: seeds, labels and a fair experiment"
week: 21
order: 3
minutes: 35
objectives:
  - read the course's Bandit, Solver and experiment code and map it to lessons 1–2
  - find why its results cannot be reproduced and why its solvers share one random stream
  - spot two labels that do not match the code
  - rewrite the experiment with per-run generators and averaged regret curves
sources:
  - {id: nu-ccrnflrl, scope: "Week 5/Module 3 - Multi Arm Bandit Draft/bandits.py (Bandit, BernoulliBandit)"}
  - {id: nu-ccrnflrl, scope: "Week 5/Module 3 - Multi Arm Bandit Draft/solvers.py (Solver, EpsilonGreedy, UCB1, BayesianUCB, ThompsonSampling)"}
  - {id: nu-ccrnflrl, scope: "Week 5/Module 3 - Multi Arm Bandit Draft/main.py (plot_results, experiment)"}
verified: false
---
# Auditing the course's bandit code: seeds, labels and a fair experiment

The course's bandit project has three files. Their design is clean: a `Bandit` class that only generates rewards, a `Solver` base class
that tracks counts and regret, and one subclass per algorithm.

```
bandits.py   BernoulliBandit(n, probas)      generate_reward(i) → 0/1
solvers.py   Solver.run(num_steps)           run_one_step() → arm; counts, actions, regrets
             EpsilonGreedy · UCB1 · BayesianUCB · ThompsonSampling
main.py      experiment(K=10, N=10 000)      runs solvers, plot_results → PNG
```

The algorithms match lessons 1–2. Four details deserve a fix.

## 1. Results cannot be reproduced

Both the bandit and every solver call `np.random.seed(int(time.time()))`. The seed is the current second, so running the script twice gives
different arm probabilities and different curves, and nobody can rerun the exact experiment from a report. Fix: take a `seed` argument and
create a generator, `rng = np.random.default_rng(seed)`, stored on the object.

## 2. All solvers share one random stream

`np.random.seed` resets numpy's single *global* generator. Creating a solver reseeds it with the current second, and creating the next
solver a moment later (usually within the same second) resets it again to the **same** seed. Each solver then runs its whole experiment
before the next starts, so it consumes the stream from where the previous solver left off; the bandit's draws and the solvers' draws are all
interleaved on one generator. The solvers are therefore not compared on independent luck, and one unlucky stretch can affect several
results. Separate generators per bandit and per solver, each with its own seed, remove the coupling.

## 3. One run is not an experiment

`experiment` plays each solver once. Lesson 1 showed how much a single bandit run varies: the optimistic agent picked the best arm in only
52 of 100 runs. Average the regret curve over many runs (each with its own seed), and report the mean with a spread.

## 4. Labels that do not match the code

- `main.py` names `EpsilonGreedy(b, 0)` "Full-exploitation". But `EpsilonGreedy` starts its estimates at `init_proba=1.0`, so this is
  *optimistic* greedy, which explores every arm at first (lesson 1). Plain greedy needs `init_proba=0`.
- The second panel's axis says "Actions sorted by θ", and the code computes `sorted_indices`, but it then plots the arms in their original
  order. Either use `sorted_indices` or change the label.
- `BayesianUCB` comments its update as a Gaussian posterior; it is a Beta posterior (lesson 2).

"Full-exploration", `EpsilonGreedy(b, 1)`, pulls a uniformly random arm each step, so its expected regret per pull is the best θ minus the
average θ. For lesson 1's bandit that is 0.8 − 0.455 = 0.345, or 690 after 2 000 pulls: a useful upper reference line for any plot.

## A fair version

```python
def run(algo, probas, steps, seed):
    rng = np.random.default_rng(seed)          # one generator per run
    ...                                          # the algorithm uses only rng
    return cumulative_regret                     # array of length steps

curves = np.array([run(algo, probas, 2000, seed) for seed in range(100)])
mean, sd = curves.mean(0), curves.std(0)
```

Every algorithm gets the same 100 seeds, so the comparison is paired: run k of every algorithm faces the same seed. Fix the bandit's
probabilities explicitly (or draw them from a seeded generator) and print them in the report.

## Common mistakes

- `np.random.seed(time.time())` "for randomness". Randomness is the default; seeds exist for reproducibility.
- Reseeding the global generator inside library classes.
- Trusting a plot label without reading the plotting code.
