---
id: w05-02-read-csv-json
title: "Reading and writing CSV and JSON"
week: 5
order: 2
minutes: 35
objectives:
  - read CSV files with the options that fix common problems (separator, header, index, dtypes, missing values, dates)
  - read JSON in its common shapes, including nested records
  - control how much of a DataFrame is displayed
  - write DataFrames back to CSV and JSON without losing information
sources:
  - {id: nu-ccmaclrl, scope: "0 - Basic Python, Pandas, matplotlib/Python Notebooks/pandas/readcsv_.ipynb (read_csv, max_rows)"}
  - {id: nu-ccmaclrl, scope: "Python Notebooks/pandas/readjson.ipynb (read_json, dictionary as JSON)"}
verified: false
---
# Reading and writing CSV and JSON

Most datasets reach you as **CSV** (comma-separated values: a text table) or **JSON** (nested key-value text, the format of
web APIs). Loading is where silent errors begin. A number read as text, a date read as a string or an ID that loses its leading
zero all break later steps without an error message.

## read_csv and the options that matter

```python
import pandas as pd
df = pd.read_csv("sales.csv")
```

The defaults assume a comma separator, one header row and `NaN` for empty cells. Real files often break one of these:

| Problem in the file | Option |
|---|---|
| separated by `;` or tabs | `sep=";"`, `sep="\t"` |
| no header row | `header=None, names=["id", "qty", "price"]` |
| a column should be the row labels | `index_col="id"` |
| codes like `"007"` lose their zeros | `dtype={"code": str}` |
| missing values written as `"-"`, `"NA"`, `"?"` | `na_values=["-", "?"]` |
| dates stay as text | `parse_dates=["date"]` |
| only some columns needed / file too big | `usecols=[...]`, `nrows=1000` |
| non-UTF-8 text (e.g. from old Excel) | `encoding="latin-1"` |

`read_csv` also accepts a URL or any file-like object. Exercises use `io.StringIO("...")` so that the CSV text sits in the code.

**Always check what you loaded**: `df.shape`, `df.dtypes` and `df.head()`. A numeric column with dtype `object` usually
means one bad cell somewhere, such as `"1,200"` or `"n/a"`.

## Display settings

Large frames print only their first and last rows. The course notebook changes this with an option:

```python
pd.options.display.max_rows = 9999    # print more rows
pd.set_option("display.max_columns", 50)
print(df.to_string())                  # print everything once, ignoring the limits
```

## JSON shapes

JSON from files and APIs comes in a few common shapes. `read_json` handles the flat ones:

```python
import io

import pandas as pd

# 1. a list of records: one object per row (the most common)
text = '[{"name": "Ana", "age": 23}, {"name": "Ben", "age": 31}]'
pd.read_json(io.StringIO(text))                   # 2 rows, columns name and age

# 2. a dict of columns: each key holds {row label: value}
text = '{"name": {"0": "Ana", "1": "Ben"}, "age": {"0": 23, "1": 31}}'
pd.read_json(io.StringIO(text))                   # the same table
```

A Python dict that already looks like that can go straight into `pd.DataFrame(d)`. You do not need a JSON file.

**Nested** JSON, where a field holds another object, needs `json_normalize`. It flattens nested keys into dotted column names:

```python
import json
records = json.loads('[{"id": 1, "user": {"name": "Ana", "city": "Cebu"}}]')
pd.json_normalize(records)        # columns: id, user.name, user.city
```

**JSON Lines** (one JSON object per line, common for logs and ML datasets) uses `pd.read_json(path, lines=True)`.

## Writing

```python
df.to_csv("out.csv", index=False)                    # index=False: no extra unnamed column
df.to_json("out.json", orient="records", indent=2)   # a list of records
df.to_json("out.jsonl", orient="records", lines=True)
```

Forgetting `index=False` is the classic mistake. When the file is read back, an extra `Unnamed: 0` column appears.

CSV stores only text, so dtypes are guessed again on every read. To keep dtypes exactly (and load faster), save to a binary
format such as `df.to_parquet("out.parquet")`.

## Summary

- `read_csv` options fix the common problems: `sep`, `header`/`names`, `index_col`, `dtype`, `na_values`, `parse_dates`, `usecols`.
- After loading, check `shape`, `dtypes` and `head()`. A number column with dtype `object` hides a bad cell.
- `read_json` reads records or column dicts. `json_normalize` flattens nested objects; `lines=True` reads JSON Lines.
- Write with `to_csv(index=False)` and `to_json(orient="records")`. Use Parquet when dtypes must survive.
