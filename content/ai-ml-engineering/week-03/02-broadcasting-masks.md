---
id: w03-02-broadcasting-masks
title: "Broadcasting, masks and aggregations"
week: 3
order: 2
minutes: 45
objectives:
  - summarise data with aggregations (mean, std, min, max, percentiles)
  - predict when broadcasting works and what shape the result has
  - filter arrays with boolean masks and count with them
  - use fancy indexing and sorting (argsort) to pick and order data
sources:
  - {id: python-data-science-handbook, scope: "Notebooks 2.04-2.08: aggregations, broadcasting, boolean masks, fancy indexing, sorting"}
verified: true
---
# Broadcasting, masks and aggregations

Last lesson you did maths on whole arrays. This lesson covers the three tools that make NumPy
genuinely expressive: **aggregations** to summarise, **broadcasting** to combine arrays of different
shapes, and **boolean masks** to select data by a condition. Together they replace most loops you'd
otherwise write in data work.

## Aggregations

```python
heights = np.array([160, 172, 181, 155, 168])
heights.mean(), heights.std(), heights.min(), heights.max()   # (167.2, 9.11..., 155, 181)
np.median(heights)                   # 168.0
np.percentile(heights, [25, 75])     # [160. 172.]   the middle half of the data
heights.argmin(), heights.argmax()   # (3, 2)   *positions* of the smallest and largest
```

On 2-D arrays they take the `axis` argument from last lesson: `data.mean(axis=0)` gives one mean
per column, which for a table of samples x features means **one mean per feature**, the most common
summary in ML.

If data may contain missing values (`np.nan`), plain `mean` returns `nan`; `np.nanmean` ignores them.

## Broadcasting

When two arrays have different shapes, NumPy tries to **stretch** the smaller one to match, without
copying data. You've already used the simplest case, an array and a single number:

```python
np.array([1, 2, 3]) + 10     # [11 12 13]: 10 is stretched to [10 10 10]
```

It works for arrays too. The classic ML use is **standardising features**: subtract each column's mean
and divide by its standard deviation:

```python
X = np.array([[1.0, 200.0],
              [2.0, 300.0],
              [3.0, 400.0]])     # shape (3, 2): 3 samples, 2 features
mu = X.mean(axis=0)              # shape (2,): [2. 300.]
sigma = X.std(axis=0)            # shape (2,)
Z = (X - mu) / sigma             # (3, 2) minus (2,) works: mu is stretched down the rows
```

**The rule.** Compare the shapes from the **right**. Two dimensions are compatible if they're equal or
one of them is 1 (a missing dimension counts as 1). Every pair must be compatible, or you get an error.

| Shapes | Result | Why |
|---|---|---|
| (3, 2) and (2,) | (3, 2) | (2,) acts as (1, 2), stretched to 3 rows |
| (3, 1) and (1, 4) | (3, 4) | both stretch: an "outer" combination |
| (3, 2) and (3,) | error | rightmost dims 2 and 3 differ, neither is 1 |

That last row is the most common broadcasting mistake. To subtract a **per-row** value, give it shape
(3, 1): `X - row_means.reshape(-1, 1)` or `X - row_means[:, None]`. Be extra careful when `X` is square: (3, 3) and (3,)
**are** compatible, so you get no error, just wrong numbers, because the values are applied per column.

## Boolean masks

A comparison on an array gives an array of `True`/`False`, called a **mask**:

```python
temps = np.array([21, 35, 28, 40, 18])
hot = temps > 30          # [False  True False  True False]
temps[hot]                # [35 40]    keep only the True positions
hot.sum()                 # 2          True counts as 1, so sum = count
hot.mean()                # 0.4        the fraction that are hot
```

Combine conditions with `&` (and), `|` (or) and `~` (not), **with parentheses**, because these operators
bind tighter than comparisons:

```python
temps[(temps > 20) & (temps < 30)]    # [21 28]
```

Python's `and`/`or` don't work on arrays: `temps > 20 and temps < 30` raises an error. Use `&` and `|`.

Masks also **assign**: `temps[temps > 35] = 35` caps every value above 35, the NumPy version of `clamp` from week 1.
`np.where(condition, a, b)` picks from `a` where true and `b` elsewhere: `np.where(temps > 30, "hot", "ok")`.

## Fancy indexing and sorting

Indexing with a **list or array of positions** picks those elements in that order:

```python
names = np.array(["Ada", "Alan", "Grace", "Linus"])
names[[2, 0]]                  # ['Grace' 'Ada']
```

`np.sort(a)` returns the sorted values; `np.argsort(a)` returns the **positions that would sort it**,
which lets you sort one array by another:

```python
scores = np.array([88, 95, 70, 91])
order = np.argsort(scores)[::-1]   # positions from highest to lowest score: [1 3 0 2]
names[order]                       # ['Alan' 'Linus' 'Ada' 'Grace']
names[order[:2]]                   # the top two
```

"Top-k by score" is everywhere in AI engineering: nearest neighbours, retrieving the most relevant
documents in RAG, the most likely next tokens. It's `argsort` plus slicing.

## Summary

- Aggregations: `mean`, `std`, `min`, `max`, `median`, `percentile`, `argmin`/`argmax`; `axis=0` for per-column; `nan`-versions skip missing values.
- Broadcasting: compare shapes from the right; each pair equal or 1. Per-column: `X - X.mean(axis=0)`; per-row: reshape to `(n, 1)`.
- Masks: `a[a > t]` filters, `mask.sum()` counts, `mask.mean()` gives a fraction; combine with `&`, `|`, `~` plus parentheses; `np.where` for either/or.
- Fancy indexing `a[[i, j]]`; `argsort` sorts one array by another; `argsort(...)[::-1][:k]` is top-k.

**Read next:** the Python Data Science Handbook notebooks 2.04-2.08.
