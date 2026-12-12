---
id: w04-05-random-numbers
title: "Random numbers, distributions and reproducibility"
week: 4
order: 5
minutes: 40
objectives:
  - explain what a pseudo-random generator and a seed are
  - draw integers, uniform and normal values with np.random.default_rng
  - shuffle, permute and sample from data, with and without replacement
  - make an experiment reproducible
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/numpy/random.ipynb (random numbers, distributions, permutations)"}
verified: false
---
# Random numbers, distributions and reproducibility

Randomness is everywhere in ML: initial weights, shuffled batches, train/test splits, dropout, data augmentation. A
computer cannot roll dice. It runs a **pseudo-random number generator** (PRNG): a deterministic algorithm whose output looks
random. Start it from the same **seed** and it produces the same sequence every time. That is what makes an experiment
repeatable.

## The modern API: a Generator object

Older tutorials (and the course notebook) call functions such as `np.random.randint` and `np.random.rand`. They use
one hidden global generator. Since NumPy 1.17 the recommended style is an explicit **Generator**:

```python
import numpy as np
rng = np.random.default_rng(42)     # seed 42 → the same numbers on every run

rng.integers(0, 10, size=5)         # 5 ints in [0, 10): the high end is excluded
rng.random(3)                       # 3 floats, uniform in [0, 1)
rng.uniform(-1, 1, size=(2, 2))     # uniform in [-1, 1)
rng.normal(loc=0, scale=1, size=4)  # normal (Gaussian), mean 0, standard deviation 1
rng.choice(["red", "green", "blue"], size=5, p=[0.6, 0.3, 0.1])   # weighted choice
```

Why prefer a Generator? It is local. Two parts of a program with their own `rng` cannot disturb each other's
sequences. It also uses a better algorithm (PCG64) than the legacy one.

| Legacy call | Generator equivalent |
|---|---|
| `np.random.seed(42)` | `rng = np.random.default_rng(42)` |
| `np.random.randint(0, 10, 5)` | `rng.integers(0, 10, 5)` |
| `np.random.rand(3)` | `rng.random(3)` |
| `np.random.randn(4)` | `rng.standard_normal(4)` |

## Distributions you will meet

- **Uniform**: every value in the range is equally likely. Used for random initial weights and for random choices.
- **Normal** $\mathcal{N}(\mu, \sigma^2)$: the bell curve. About 68% of values fall within $\mu \pm \sigma$ and about 95% within $\mu \pm 2\sigma$. Noise and many measurements look like this.
- **Binomial** `rng.binomial(n, p)`: the number of successes in n yes/no trials, e.g. heads in 10 coin flips.
- **Poisson** `rng.poisson(lam)`: counts of events per interval, such as requests per second.

Check a sample against its distribution: the mean and standard deviation of `rng.normal(5, 2, 100_000)` are close to 5 and 2.
They are not exact, because a sample only estimates the distribution.

## Shuffling and sampling

```python
x = np.arange(10)
rng.permutation(x)               # a shuffled copy; x is unchanged
rng.shuffle(x)                   # shuffles x in place, returns None
rng.choice(x, size=3, replace=False)   # 3 different elements
rng.choice(x, size=10, replace=True)   # a bootstrap sample: repeats allowed
```

To shuffle **two arrays in the same order** (features and labels), permute the indices once and apply them to both:

```python
idx = rng.permutation(len(X))
X, y = X[idx], y[idx]            # rows stay matched with their labels
```

Shuffling X and y separately would destroy the link between each example and its label. That is a silent bug: the code runs,
but the model learns noise.

## Reproducibility in practice

1. Create one `rng = np.random.default_rng(SEED)` at the start and pass it to the functions that need randomness.
2. Record the seed with the results.
3. Other libraries have their own generators: `random.seed`, `torch.manual_seed`. Seed each one you use.
4. Run an experiment with several seeds and report the spread. A result that holds for only one seed is luck.

## Summary

- A PRNG is deterministic: the same seed gives the same sequence.
- Use `rng = np.random.default_rng(seed)` with `integers`, `random`, `uniform`, `normal` and `choice`.
- `permutation` returns a shuffled copy; `shuffle` works in place. `choice(..., replace=False)` samples without repeats.
- Shuffle features and labels with one shared index permutation.
