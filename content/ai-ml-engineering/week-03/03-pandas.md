---
id: w03-03-pandas
title: "pandas DataFrames"
week: 3
order: 3
minutes: 50
objectives:
  - build and load DataFrames, and inspect them quickly
  - select columns and rows with [], loc and iloc, and filter with conditions
  - add computed columns and handle missing values
  - summarise with groupby and combine tables with merge
sources:
  - {id: python-data-science-handbook, scope: "Notebooks 3.01-3.04 (objects, indexing and selection, operations, missing values), 3.07 Merge and join, 3.08 Aggregation and grouping"}
verified: true
---
# pandas DataFrames

NumPy is great for grids of numbers. Real data is usually a **table**: columns with names and different
types (text, numbers, dates) and rows that are records. **pandas** gives you that table, the
**DataFrame**, built on NumPy arrays. It's the standard tool for loading, cleaning and exploring data
before any model sees it, and data cleaning is often most of the work in an ML project.

```python
import pandas as pd
```

## Creating and loading

```python
df = pd.DataFrame({
    "name":  ["Ada", "Alan", "Grace", "Linus"],
    "team":  ["ml", "infra", "ml", "infra"],
    "score": [92, 85, 97, None],
    "hours": [30, 25, 40, 35],
})
```

Most data arrives as a file: `pd.read_csv("data.csv")`, `pd.read_json(...)`, `pd.read_excel(...)`;
and `df.to_csv("out.csv", index=False)` saves one.

First moves with any new dataset:

```python
df.head()          # first 5 rows
df.shape           # (4, 4)   rows, columns
df.info()          # column names, types, non-missing counts
df.describe()      # count, mean, std, min, quartiles, max for number columns
df["team"].value_counts()   # how many of each value
```

Each column is a **Series**: a 1-D array with labels. `df["score"]` is a Series, with methods like
`df["score"].mean()`. Two differences from NumPy matter. pandas **skips missing values**, where NumPy's `mean` returns `nan`.
And pandas' `std` divides by n - 1 (the sample formula), where NumPy's divides by n, so the two give slightly different results.

## Selecting data

```python
df["name"]                    # one column -> Series
df[["name", "score"]]         # several columns -> DataFrame (note the double brackets)

df.loc[0, "name"]             # by LABEL: row label 0, column "name" -> 'Ada'
df.loc[df["team"] == "ml", ["name", "score"]]   # rows by condition, chosen columns
df.iloc[0:2, 1:3]             # by POSITION: first two rows, columns 1-2 (like NumPy slicing)
```

`loc` uses labels (and includes the end of a label slice); `iloc` uses integer positions (and excludes
the end, as usual). When in doubt, use `loc` with conditions, which is what you'll need most.

**Filtering** uses boolean masks exactly like NumPy, with `&`, `|` and parentheses:

```python
df[(df["team"] == "ml") & (df["hours"] > 30)]    # Grace
df[df["name"].str.startswith("A")]               # string methods live under .str
df.sort_values("score", ascending=False)         # sort rows by a column
```

## New columns and missing values

Operations on columns are vectorized:

```python
df["per_hour"] = df["score"] / df["hours"]       # a new column
df["passed"] = df["score"] >= 90
```

Missing values show up as `NaN` (or `None`). Find them before they quietly break your analysis:

```python
df.isna().sum()          # missing values per column
df.dropna()              # drop rows with any missing value
df["score"].fillna(df["score"].mean())   # or fill them, here with the column mean
# each returns a new object; keep the change with df = df.dropna() or df["score"] = df["score"].fillna(...)
```

Comparisons hide missing values: `NaN >= 90` is `False`, so the `passed` column above says Linus failed, when his
score is simply unknown. Deal with missing values before you compare.

Dropping or filling is a real decision: dropping loses rows, and filling invents values. Week 5 comes back
to this.

## Grouping: split, apply, combine

`groupby` answers questions like "average score per team":

```python
df.groupby("team")["score"].mean()
# team
# infra    85.0      (Linus's missing score is skipped)
# ml       94.5

df.groupby("team").agg(avg_score=("score", "mean"), total_hours=("hours", "sum"), people=("name", "count"))
```

It **splits** the rows by team, **applies** a summary to each group, and **combines** the results into a
new table. This single idea covers a huge share of everyday data analysis.

## Combining tables

`merge` joins two tables on a shared column, like a database join:

```python
teams = pd.DataFrame({"team": ["ml", "infra"], "lead": ["Grace", "Linus"]})
df.merge(teams, on="team")        # every person gets their team's lead
```

`how="left"` keeps every row of the left table even without a match (missing values fill the gaps);
the default `"inner"` keeps only rows that match in both. `pd.concat([df1, df2])` stacks tables with
the same columns.

## Summary

- `pd.DataFrame({...})` or `pd.read_csv(...)`; inspect with `head`, `shape`, `info`, `describe`, `value_counts`.
- Columns: `df["col"]`, `df[["a", "b"]]`; rows and columns: `loc` (labels, conditions) and `iloc` (positions).
- Filter with masks (`&`, `|`, parentheses), sort with `sort_values`, add columns with vectorized maths.
- Missing values: `isna().sum()`, then `dropna` or `fillna`, deliberately.
- `groupby(...).agg(...)` for per-group summaries; `merge(..., on=..., how=...)` to join tables.

**Read next:** the Python Data Science Handbook notebooks 3.01-3.04, 3.07 and 3.08.
