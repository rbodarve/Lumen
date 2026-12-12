---
id: w05-03-analyse-map-apply
title: "Analysing a DataFrame, and transforming it with map, apply and replace"
week: 5
order: 3
minutes: 40
objectives:
  - inspect a new dataset with head, tail, info, describe, value_counts and isna
  - transform columns with vectorised operations, map, replace and apply, and choose between them
  - bin a numeric column into categories with pd.cut
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/pandas/analyzingdata.ipynb (viewing data contents, viewing data information)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/pandas/map.ipynb (computing a new column from an existing one)"}
verified: false
---
# Analysing a DataFrame, and transforming it with map, apply and replace

Before you train a model, you look at the data. This step usually finds the problems that would otherwise ruin the model:
missing values, impossible numbers, one class with 95% of the rows. Then you **transform** the columns into the form a
model needs.

## A first-look checklist

```python
df.head(), df.tail(3)        # the first / last rows: do the values look sane?
df.shape                     # rows × columns
df.info()                    # dtypes, non-null counts, memory: one summary for every column
df.describe()                # count, mean, std, min, quartiles, max of the numeric columns
df.describe(include="object")   # count, unique, top, freq of the text columns
df["city"].value_counts()    # how often each category occurs (normalize=True for fractions)
df.isna().sum()              # missing values per column
df.duplicated().sum()        # fully repeated rows
```

Read `describe()` like a detective:

- **min/max**: an age of -1 or 250 is a data-entry error.
- **mean vs 50% (median)**: a mean far above the median means a long right tail (incomes, prices). A few large values pull the mean up.
- **count** below the row count means missing values.

`value_counts()` on the **label** column shows class balance. With 95% of the rows in one class, a model that always predicts
that class scores 95% accuracy and has learned nothing. Week 6 returns to this.

## Four ways to transform a column, fastest first

**1. Vectorised arithmetic and methods.** Use them whenever they exist:

```python
df["total"] = df["qty"] * df["price"]
df["name"] = df["name"].str.strip().str.title()     # .str: string methods for a whole column
df["year"] = df["date"].dt.year                     # .dt: date parts
```

**2. `map`: one value in, one value out, per element of a Series.** Pass a dict for a lookup or a function:

```python
df["size_code"] = df["size"].map({"small": 0, "medium": 1, "large": 2})
df["doubled"] = df["number"].map(lambda x: x * 2)   # works, but df["number"] * 2 is faster
```

A value missing from the dict becomes `NaN`. That is useful, because it exposes unexpected categories.

**3. `replace`: change only the listed values and keep everything else.**

```python
df["city"] = df["city"].replace({"MNL": "Manila", "Cebu City": "Cebu"})
```

`map` with a dict turns *unlisted* values into `NaN`; `replace` leaves them alone.

**4. `apply`: a Python function per element, or per row with `axis=1`.**

```python
df["label"] = df.apply(lambda r: "bulk" if r["qty"] > 10 and r["price"] < 50 else "normal", axis=1)
```

`apply(axis=1)` calls Python once per row. It is slow on large tables. The same rule vectorised is
`np.where((df.qty > 10) & (df.price < 50), "bulk", "normal")`, last week's mask tools.

| Need | Use |
|---|---|
| arithmetic, string, date operations | vectorised (`+`, `.str`, `.dt`) |
| a lookup table | `map(dict)` |
| fix a few spellings | `replace(dict)` |
| logic over several columns that you cannot vectorise | `apply(axis=1)` |

## Binning numbers into categories

```python
df["age_group"] = pd.cut(df["age"], bins=[0, 17, 39, 64, 120],
                         labels=["minor", "young adult", "adult", "senior"])
```

Bins are *right-inclusive*: `(17, 39]` holds 18 through 39. `pd.qcut(df["income"], 4)` instead makes four groups with equal
numbers of rows (quartiles).

## Summary

- First look: `head`, `info`, `describe`, `value_counts`, `isna().sum()`, `duplicated().sum()`.
- In `describe`, check min/max for impossible values, mean vs median for skew, and count for missing values.
- Prefer vectorised operations. `map(dict)` looks values up (unlisted → NaN); `replace` changes only listed values; `apply(axis=1)` is the slow last resort.
- `pd.cut` bins by edges (right-inclusive); `pd.qcut` bins by quantiles.
