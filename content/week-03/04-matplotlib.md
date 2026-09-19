---
id: w03-04-matplotlib
title: "Plotting with Matplotlib"
week: 3
order: 4
minutes: 40
objectives:
  - make line, scatter and histogram plots with the Figure/Axes interface
  - label plots properly (title, axes, legend) and save them to files
  - arrange several plots in one figure with subplots
  - pick the right plot for the question you're asking
sources:
  - {id: python-data-science-handbook, scope: "Notebooks 4.00-4.02 (intro, line and scatter plots), 4.05 Histograms, 4.06 Legends, 4.08 Multiple subplots"}
verified: false
---
# Plotting with Matplotlib

A plot is often the fastest way to understand data or spot a bug. A training loss that suddenly
jumps, a feature with a strange outlier, two classes that overlap: you see it in a second on a chart and
might miss it for an hour in a table of numbers. **Matplotlib** is Python's standard plotting library; pandas
and seaborn plotting are built on it.

```python
import matplotlib.pyplot as plt
import numpy as np
```

## Figure and Axes

Matplotlib has two styles. Use the **object-oriented** one: create a **Figure** (the whole image) and
one or more **Axes** (the individual plots), then call methods on the Axes:

```python
x = np.linspace(0, 10, 100)

fig, ax = plt.subplots(figsize=(6, 4))      # one figure, one axes, 6x4 inches
ax.plot(x, np.sin(x), label="sin(x)")
ax.plot(x, np.cos(x), label="cos(x)", linestyle="--")
ax.set_title("Two waves")
ax.set_xlabel("x")
ax.set_ylabel("value")
ax.legend()
fig.savefig("waves.png", dpi=150, bbox_inches="tight")   # save to a file
plt.show()                                               # open a window (in a script)
```

In Jupyter notebooks, plots appear below the cell automatically. In a script, `plt.show()` opens a
window (WSL shows it on your Windows desktop). Saving with `savefig` works anywhere.

A plot without labels is a puzzle: always give it a **title, axis labels with units, and a legend**
when there's more than one line.

## The three plots you'll use most

**Line plot**: a value that changes along something ordered (time, training steps):

```python
steps = np.arange(1, 51)
loss = 2.5 * np.exp(-steps / 12) + 0.1
ax.plot(steps, loss)
```

**Scatter plot**: the relationship between two variables, one point per sample:

```python
rng = np.random.default_rng(0)
height = rng.normal(170, 8, 200)
weight = 0.9 * height - 85 + rng.normal(0, 5, 200)
ax.scatter(height, weight, s=10, alpha=0.6)   # s = point size, alpha = transparency
```

**Histogram**: how the values of one variable are distributed:

```python
ax.hist(height, bins=20, edgecolor="white")
```

A histogram answers questions a mean alone can't: are values symmetric, skewed, or clumped in two
groups? Are there outliers? Always look at the distribution of a feature before trusting its mean.

| Question | Plot |
|---|---|
| How does it change over time or steps? | line |
| Are these two variables related? | scatter |
| What values does this variable take, and how often? | histogram |
| How do groups compare? | bar chart (`ax.bar`) or box plot (`ax.boxplot`) |

## Several plots in one figure

`plt.subplots(rows, cols)` gives a grid of Axes, returned as a NumPy array:

```python
fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))
axes[0].plot(steps, loss);          axes[0].set_title("Loss")
axes[1].scatter(height, weight, s=8); axes[1].set_title("Height vs weight")
axes[2].hist(height, bins=20);      axes[2].set_title("Height distribution")
fig.tight_layout()                  # stop labels overlapping
```

## pandas plots too

A DataFrame can plot its own columns, using Matplotlib underneath and returning an Axes you can style:

```python
ax = df.plot(x="hours", y="score", kind="scatter", title="Score vs hours")
ax.set_xlabel("study hours")
```

## Honest plots

- Start bar-chart axes at zero; truncated axes exaggerate differences.
- Label units ("seconds", "%", "tokens").
- Don't over-smooth or cherry-pick a range to make a result look better. You'll care about this a lot
  in week 11, when you evaluate AI systems.

## Summary

- `fig, ax = plt.subplots()`, then `ax.plot`, `ax.scatter`, `ax.hist`, `ax.bar`; set a title, labels and a legend.
- `fig.savefig("file.png", dpi=150, bbox_inches="tight")` saves; `plt.show()` displays.
- `plt.subplots(r, c)` returns an array of Axes; `fig.tight_layout()` tidies spacing.
- Line for change over time, scatter for relationships, histogram for distributions.

**Read next:** the Python Data Science Handbook notebooks 4.00-4.02, 4.05, 4.06 and 4.08.
