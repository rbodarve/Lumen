---
id: w02-03-csv-files
title: "CSV files: tables of data"
week: 2
order: 3
minutes: 40
objectives:
  - read a CSV file into a list of dictionaries with csv.DictReader
  - convert text fields into numbers before calculating or comparing
  - filter, sort and summarise rows
  - fill a prompt template from each row of a table
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 3: Vacation planning using CSV files"}
  - {id: think-python-3e, scope: "8.4 String comparison"}
  - {id: python-tutorial-312, scope: "Section 10.12 Batteries Included (the csv module)", page: 95}
verified: false
---
# CSV files: tables of data

A **CSV** file (comma-separated values) is a table saved as plain text: one row per line, columns separated by commas, and usually
a first line with the column names. Spreadsheets export it and almost every tool reads it. The course plans a vacation from one:

```
city,country,days,budget
Kyoto,Japan,4,52000
Hanoi,Vietnam,3,21000
"Seoul, Gangnam",South Korea,5,60000
```

## Reading with the csv module

Do not split lines on commas yourself: the last row shows why. A field that contains a comma is wrapped in quotes, and only a real
CSV reader handles that correctly. Python's built-in `csv` module is that reader:

```python
import csv

with open("trips.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print(rows[0])
# {'city': 'Kyoto', 'country': 'Japan', 'days': '4', 'budget': '52000'}
```

`DictReader` uses the header line as keys, so each row becomes a dictionary: `rows[0]["city"]` is `"Kyoto"`. That is the
list-of-dictionaries shape from week 1's lesson 6. `newline=""` is what the `csv` documentation asks for when opening the file: it
lets the reader handle line breaks inside quoted fields.

## Every field is text

Look at `'days': '4'`. CSV has no types: every value arrives as a **string**. So:

```python
rows[0]["days"] + 1          # TypeError: can only concatenate str (not "int") to str
"10" < "9"                   # True! strings compare letter by letter
int(rows[0]["days"]) + 1     # 5
```

The second line is the dangerous one, because it gives no error, just a wrong answer: sorting text numbers puts `"10000"` before
`"9000"`. Convert numbers right after reading:

```python
for row in rows:
    row["days"] = int(row["days"])
    row["budget"] = float(row["budget"])
```

An empty cell arrives as `""`, and `int("")` raises a `ValueError`. Decide what an empty cell means (skip the row, or a default)
before converting.

## Filter, sort, summarise

With numbers converted, week 1's tools do the rest:

```python
cheap = [r for r in rows if r["budget"] <= 30000]
by_cost = sorted(rows, key=lambda r: r["budget"])        # cheapest first
total_days = sum(r["days"] for r in rows)
```

`sorted(..., key=...)` sorts by whatever the key function returns for each row; `reverse=True` sorts from high to low. The
`lambda r: r["budget"]` is a one-line function: "given a row r, return its budget".

## One prompt per row

The course's vacation planner builds a prompt for each destination from its row:

```python
for row in rows:
    prompt = f"""Plan a {row['days']}-day trip to {row['city']}, {row['country']}.
Total budget: {row['budget']:,.0f} pesos. Suggest one main activity per day."""
```

Inside an f-string, use the other kind of quote for the keys: `{row['city']}` inside `f"..."`. Using the same quotes ends the string
early in Python versions before 3.12.

## Writing a CSV

`csv.DictWriter` writes rows back, with a header:

```python
with open("plan.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["city", "days"])
    writer.writeheader()
    for row in rows:
        writer.writerow({"city": row["city"], "days": row["days"]})
```

For larger tables, the **pandas** library (week 2's lesson 5 shows how to install and import packages) reads a CSV into a table in
one line, `pd.read_csv`, and guesses number types for you. The `csv` module is enough for the course's examples and has nothing to
install.

> **Takeaway:** read CSV with `csv.DictReader` (and `newline=""`), not by splitting on commas. Every field is a string: convert
> numbers before you compare, sort or add them. Then filter, sort and fill prompts as with any list of dictionaries.
