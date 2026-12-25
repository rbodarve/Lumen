---
id: w04-06-pyplot-scatter
title: "pyplot in depth: figures, axes, line plots and scatter plots"
week: 4
order: 6
minutes: 45
objectives:
  - explain the Figure/Axes model and choose the object-oriented API over plt.* state calls
  - draw line plots with format strings, several series, a legend and subplots
  - draw scatter plots whose colour and size encode extra variables, with a colorbar
  - save a figure at a chosen resolution
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/matlplotlib/pyplot.ipynb (plotting x and y points, markers, lines, labels, grid, subplots)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/matlplotlib/scatterplot.ipynb (scatter, colours, colormap, size, alpha)"}
verified: false
---
# pyplot in depth: figures, axes, line plots and scatter plots

Week 3 used matplotlib for quick plots of a table. This lesson explains how matplotlib is organised, so that you can build
the plots ML work needs: loss curves, comparisons of several models, and scatter plots of data coloured by class.

## Figure and Axes

```
 Figure  (the whole window or image file)
 ┌──────────────────────────────────────┐
 │  Axes 1 (one plot)   Axes 2          │
 │  ┌───────────────┐   ┌─────────────┐ │
 │  │ title         │   │             │ │
 │  │ lines, points │   │             │ │
 │  │ x/y axis      │   │             │ │
 │  └───────────────┘   └─────────────┘ │
 └──────────────────────────────────────┘
```

A **Figure** holds one or more **Axes**. An Axes is one plot, with its own x and y axis, title and legend. (The name is
confusing: an *Axes* is a whole plot; an *Axis* is one of its number lines.)

matplotlib has two styles:

```python
import matplotlib.pyplot as plt
import numpy as np

# 1. pyplot state style: plt.* acts on "the current Axes"
plt.plot([1, 2, 3], [2, 4, 1])
plt.title("state style")

# 2. object-oriented style: you hold the objects and call their methods
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 4, 1])
ax.set_title("OO style")
```

The course notebooks use the state style, which is fine for one quick plot. Prefer the **OO style** in scripts and
functions: with several Axes, "the current one" becomes ambiguous, and functions that take an `ax` argument are easy to reuse.
Most method names add `set_`: `plt.xlabel` becomes `ax.set_xlabel`.

## Line plots

`ax.plot(x, y, fmt)` joins points with lines. The optional format string combines **marker**, **line style** and **colour**:

```python
x = np.linspace(0, 2 * np.pi, 100)       # 100 points make a smooth curve
fig, ax = plt.subplots()
ax.plot(x, np.sin(x), "b-", label="sin")          # blue solid line
ax.plot(x, np.cos(x), "r--", label="cos")         # red dashed line
ax.plot([0, np.pi], [0, 0], "ko", label="zeros")  # black circles, no line
ax.set_xlabel("x (radians)")
ax.set_ylabel("value")
ax.legend()                     # uses each line's label
ax.grid(True, alpha=0.3)
```

Common codes: markers `o . s ^ x`, lines `- -- : -.`, colours `b g r c m y k`. Use keywords for anything finer:
`ax.plot(x, y, color="tab:orange", linewidth=2, marker="o", markersize=4)`.

Useful extras:
- `ax.set_xlim(0, 10)`, `ax.set_ylim(...)` fix the visible range.
- `ax.set_yscale("log")` shows training loss, which falls by orders of magnitude, much better than a linear scale.
- `ax.axhline(0.9, linestyle=":")` draws a reference line, such as a target accuracy.

## Several plots: subplots

```python
fig, axes = plt.subplots(2, 2, figsize=(8, 6), sharex=True)   # axes has shape (2, 2)
axes[0, 0].plot(x, np.sin(x))
axes[1, 1].hist(np.random.default_rng(0).normal(size=500), bins=30)
fig.suptitle("Four views")
fig.tight_layout()               # stops titles and labels from overlapping
```

`axes` is a NumPy array of Axes, indexed exactly like last lessons' arrays. `figsize` is in inches.

## Scatter plots that carry more information

`ax.scatter(x, y)` draws one marker per point and no lines. Unlike `plot`, each point can have its own **colour** (`c=`) and
**size** (`s=`, in points²), so a 2-D plot can show four variables:

```python
rng = np.random.default_rng(1)
x, y = rng.normal(size=(2, 200))
label = (x + y > 0).astype(int)         # a class per point
weight = rng.uniform(10, 100, 200)

fig, ax = plt.subplots()
pts = ax.scatter(x, y, c=label, s=weight, cmap="viridis", alpha=0.6, edgecolors="none")
fig.colorbar(pts, ax=ax, label="class")
ax.set_xlabel("feature 1")
ax.set_ylabel("feature 2")
```

- `cmap` maps numbers to colours. Choose `"viridis"` (the default) or another *perceptually uniform* map. It reads correctly in
  greyscale and for colour-blind readers, unlike the rainbow map `"jet"`.
- `alpha` (0-1) makes markers transparent, so dense regions look darker instead of hiding each other.
- A **colorbar** is the legend for a continuous `c`. For a few classes, call `scatter` once per class with a `label=` and use `ax.legend()` instead.

A scatter plot of two features coloured by class is the first plot to make for a classification dataset. It shows at once whether
the classes separate easily.

## Saving

```python
fig.savefig("plot.png", dpi=150, bbox_inches="tight")   # raster, for slides and reports
fig.savefig("plot.pdf")                                 # vector, sharp at any zoom
plt.close(fig)                                          # free memory when making many figures
```

Call `savefig` **before** `plt.show()`. When the window closes, pyplot forgets the figure, so a later
`plt.savefig` saves a new, empty one. `fig.savefig` still works, because you hold the figure, but saving
first is the safe habit.

## Summary

- A Figure contains Axes; each Axes is one plot. Prefer `fig, ax = plt.subplots()` and `ax.*` methods.
- `ax.plot(x, y, "r--", label=...)` draws lines. Add `legend`, `grid`, axis limits and a log scale as needed.
- `plt.subplots(rows, cols)` returns an array of Axes. `tight_layout` fixes overlaps.
- `ax.scatter` can encode colour (`c`, `cmap`), size (`s`) and transparency (`alpha`). Add a colorbar or legend.
- `savefig` before `show`; use PNG with a dpi for raster output and PDF for vector output.
