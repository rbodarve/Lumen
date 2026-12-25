---
id: w05-01-series-dataframe-index
title: "pandas in depth: Series, DataFrame, the index and alignment"
week: 5
order: 1
minutes: 40
objectives:
  - explain how a Series and a DataFrame are built from NumPy arrays plus an index
  - create them from lists, dicts and arrays, with default or named labels
  - select rows with loc (labels) and iloc (positions) and predict the result type
  - predict how pandas aligns two Series by label, and where NaN appears
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/pandas/pandas.ipynb (why pandas, creating a DataFrame)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/pandas/series.ipynb (labels, creating labels, Series from a dict)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/pandas/dataframe.ipynb (locate row, named indexes)"}
verified: false
---
# pandas in depth: Series, DataFrame, the index and alignment

Week 3 used pandas to load, clean and group a table. This lesson looks underneath. A pandas object is a NumPy array
(last week) plus an **index** of labels. Most pandas behaviour that surprises people comes from the index.

## A Series: values plus labels

```python
import pandas as pd
s = pd.Series([4, 7, 1])                       # default labels 0, 1, 2
s = pd.Series([4, 7, 1], index=["a", "b", "c"])
s = pd.Series({"a": 4, "b": 7, "c": 1})        # from a dict: keys become labels
s.values          # array([4, 7, 1])           the NumPy array underneath
s.index           # Index(['a', 'b', 'c'])
s["b"]            # 7
s[s > 3]          # a boolean mask works like in NumPy, and keeps the labels
```

```
 Series            DataFrame
 index │ value     index │ name  age  city      each column is a Series
 ──────┼──────     ──────┼────────────────      all columns share one index
   a   │   4         0   │ Ana    23  Manila
   b   │   7         1   │ Ben    31  Cebu
   c   │   1         2   │ Cai    27  Davao
```

## A DataFrame: columns that share an index

```python
df = pd.DataFrame({"name": ["Ana", "Ben", "Cai"],
                   "age": [23, 31, 27],
                   "city": ["Manila", "Cebu", "Davao"]})
df["age"]          # one column → a Series
df[["name", "age"]]   # a list of columns → a DataFrame
df.dtypes          # name object, age int64, city object (pandas 2): one dtype per column
df.shape           # (3, 3)
```

Unlike a NumPy array, each **column** has its own dtype. Text columns have the dtype `object` in pandas 2. pandas 3 gives them a dedicated `str` dtype.

## Named indexes

Any column can become the index, so rows can be found by a meaningful key:

```python
people = df.set_index("name")
people.loc["Ben"]                 # the row for Ben, as a Series
people.reset_index()              # back to 0, 1, 2 with name as a column
```

## loc vs iloc

| | `loc` | `iloc` |
|---|---|---|
| selects by | **labels** | integer **positions** |
| slice end | **included** | excluded (like Python) |
| example | `people.loc["Ana":"Ben", "age"]` | `df.iloc[0:2, 1]` |

```python
df.loc[0]                 # the row with label 0 → a Series
df.loc[[0, 2]]            # two rows → a DataFrame
df.loc[df["age"] > 25, "name"]   # mask for rows, label for the column
df.iloc[-1]               # the last row, whatever its label
df.iloc[:, 0]             # the first column
```

After sorting or filtering, labels and positions differ. Then `df.loc[0]` and `df.iloc[0]` return **different rows**.
Use `loc` when you mean "the row called 0" and `iloc` when you mean "the first row".

Write with `loc` too: `df.loc[df["age"] > 30, "senior"] = True`. Chained indexing such as `df[df["age"] > 30]["senior"] = True`
may write into a temporary copy and change nothing. pandas 2 warns about it with a `SettingWithCopyWarning`. pandas 3 turns on
"copy-on-write", and then chained assignment *never* changes the original.

## Alignment: operations match labels, not positions

When two Series are combined, pandas lines them up **by label**. A label that exists in only one of them gives `NaN`:

```python
a = pd.Series({"x": 1, "y": 2, "z": 3})
b = pd.Series({"y": 10, "z": 20, "w": 30})
a + b          # w NaN, x NaN, y 12.0, z 23.0
a.add(b, fill_value=0)   # w 30.0, x 1.0, y 12.0, z 23.0
```

NumPy would add element 0 to element 0. pandas adds "y" to "y". Alignment protects you when two tables list
the same items in different orders. It also explains the sudden `NaN`s, and why an int column becomes float:
NumPy has no integer `NaN`.

## Summary

- A Series = a NumPy array + an index. A DataFrame = columns (Series) that share one index, each with its own dtype.
- `set_index` makes a column the row labels; `reset_index` undoes it.
- `loc` uses labels and includes the slice end; `iloc` uses positions and excludes it. Write with `df.loc[mask, col] = ...`.
- Arithmetic aligns by label. Missing labels give `NaN` unless you pass `fill_value`.
