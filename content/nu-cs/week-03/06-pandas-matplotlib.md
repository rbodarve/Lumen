---
id: w03-06-pandas-matplotlib
title: "pandas and matplotlib: tables and plots for machine learning"
week: 3
order: 6
minutes: 50
objectives:
  - load a CSV into a DataFrame and inspect it with head, info and describe
  - select columns and rows with [], loc, iloc and boolean masks
  - handle missing values, add derived columns, and summarise with groupby
  - draw line, scatter and histogram plots with labels
sources:
  - {id: nu-ccmaclrl, scope: "Course Materials (CCMACLRL-main)/0 - Basic Python, Pandas, matplotlib/Cheat Sheets: pandas1.pdf, pandas2.pdf, matplotlib.pdf"}
  - {id: nu-ccmaclrl, scope: "Course Materials (CCMACLRL-main)/0 - Basic Python, Pandas, matplotlib/Python Notebooks: numpy, pandas, matlplotlib folders"}
verified: false
---
# pandas and matplotlib: tables and plots for machine learning

Almost every ML project starts the same way: load a table, look at it, clean it, plot it. **pandas**
handles the table. **matplotlib** draws the plots. Both sit on **NumPy** arrays, which the course notebooks
introduce first. This lesson covers the 20% of each library you will use 80% of the time.

## Series and DataFrame

A `Series` is one labelled column. A `DataFrame` is a table: columns of Series that share one row index.

```python
import pandas as pd

df = pd.DataFrame({
    "name":  ["Ana", "Ben", "Cy", "Dee"],
    "dept":  ["IT", "HR", "IT", "HR"],
    "hours": [40, 35, None, 42],
    "rate":  [250.0, 200.0, 300.0, 220.0],
})
# or from a file:  df = pd.read_csv("employees.csv")
```

## Look before you touch

```python
df.head()          # first 5 rows
df.shape           # (4, 4): rows, columns
df.info()          # column types and non-null counts: shows missing values at once
df.describe()      # count, mean, std, min, quartiles, max of numeric columns
df["dept"].value_counts()   # how often each category appears
```

`info()` showing `hours  3 non-null` out of 4 rows is your first warning that data is missing.

## Selecting data

```python
df["rate"]                       # one column (a Series)
df[["name", "rate"]]             # several columns (a DataFrame)
df.loc[0, "name"]                # by label: row 0, column 'name' → 'Ana'
df.iloc[0:2]                     # by position: the first two rows
df[df["rate"] > 220]             # boolean mask: rows where the condition is True
df[(df["dept"] == "IT") & (df["rate"] > 260)]   # combine with & and |, each side in parentheses
```

Use `&` and `|` on masks, not `and`/`or`. They work element by element.

## Cleaning and new columns

```python
df["hours"].isna().sum()                      # 1 missing value
df["hours"] = df["hours"].fillna(df["hours"].median())   # fill with the median (40)
# or: df = df.dropna(subset=["hours"])        # drop rows instead
df["pay"] = df["hours"] * df["rate"]          # vectorised: no loop needed
```

Operations on whole columns are **vectorised**: they run in fast compiled code. Avoid looping over rows
with `for`. It is slower by orders of magnitude, and longer to write.

## Summarising: groupby

```python
df.groupby("dept")["pay"].mean()              # average pay per department
df.groupby("dept").agg(total=("pay", "sum"), people=("name", "count"))
df.sort_values("pay", ascending=False).head(3)
```

`groupby` follows **split-apply-combine**: split the rows by key, apply a function to each group, then combine the results.

## matplotlib: three plots you will use constantly

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.scatter(df["hours"], df["pay"])            # relation between two numeric columns
ax.set_xlabel("hours per week")
ax.set_ylabel("weekly pay (PHP)")
ax.set_title("Pay vs hours")
plt.show()                                    # or fig.savefig("pay.png", dpi=150)
```

| Plot | Call | Use it to see |
|---|---|---|
| Line | `ax.plot(x, y)` | a trend over time or steps, e.g. training loss per epoch |
| Scatter | `ax.scatter(x, y)` | the relation between two variables |
| Histogram | `ax.hist(values, bins=20)` | the distribution of one variable |
| Bar | `ax.bar(labels, heights)` | comparing categories |

Always label the axes, with units. A plot without labels cannot be checked by anyone, including you next week.

## Summary

- A DataFrame is a table of Series sharing an index. Load with `read_csv`, inspect with `head`, `info`, `describe`.
- Select with `[]`, `loc` (labels), `iloc` (positions) and boolean masks combined with `&` and `|`.
- Fix missing values with `fillna` or `dropna`. Use vectorised column maths, and summarise with `groupby`.
- matplotlib: `fig, ax = plt.subplots()`, then `plot`, `scatter`, `hist` or `bar`, and always label the axes.
