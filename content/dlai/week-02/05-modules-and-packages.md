---
id: w02-05-modules-and-packages
title: "Modules and packages: using other people's code"
week: 2
order: 5
minutes: 45
objectives:
  - import functions from your own .py file, and from Python's built-in modules
  - use math, random, statistics and datetime for everyday jobs
  - install a third-party package with pip into the right environment
  - read a short pandas and matplotlib example and know what each line does
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 4: Using functions from a local file; Built-in packages; Using third-party packages; Installing packages; Install Python on your computer"}
  - {id: python-tutorial-312, scope: "Chapter 6 Modules (6.1.2 The Module Search Path, p. 51)", page: 49}
  - {id: python-tutorial-312, scope: "Section 10.6 Mathematics, 10.8 Dates and Times", page: 92}
  - {id: python-tutorial-312, scope: "Section 12.3 Managing Packages with pip", page: 106}
verified: false
---
# Modules and packages: using other people's code

Module 4 of the course is about not writing everything yourself. Python comes with a large **standard library**, and thousands of
**packages** add more. Using them well is most of everyday programming.

## Importing from your own file

Any `.py` file is a **module**. If `helpers.py` sits next to your notebook or script:

```python
# helpers.py
def itinerary_prompt(city, days, style="relaxed"):
    return f"Plan a {style} {days}-day trip to {city}. One activity per day."
```

```python
from helpers import itinerary_prompt
print(itinerary_prompt("Kyoto", 4))
```

This is how the course gives you `print_llm_response`: it lives in a file of helper functions next to the notebooks. Python looks for
a module among its built-in ones first, then in the folder of your script or notebook, then in the rest of the standard library, and
last among the installed packages. So do not name your own file `random.py` or `csv.py`: it hides the real module, and the errors that follow make no sense.

## Three ways to import

```python
import math                    # use as math.sqrt(16)
from math import sqrt          # use as sqrt(16)
import pandas as pd            # a short alias, by convention
```

The first keeps it clear where a name comes from. The second is shorter for a name you use often. Avoid `from math import *`: it
dumps every name into your file and can silently replace your own.

## Built-in modules worth knowing

| module | for | example |
|---|---|---|
| `math` | maths functions | `math.sqrt(2)`, `math.isclose(a, b)`, `math.pi` |
| `random` | random choices | `random.choice(cities)`, `random.shuffle(tasks)` |
| `statistics` | simple statistics | `statistics.mean(xs)`, `statistics.median(xs)` |
| `datetime` | dates and times | `date.today()`, `date(2027, 1, 15) - date.today()` |
| `csv`, `json`, `pathlib` | files | lessons 1 and 3 of this week, and lesson 6 |

`random` is not truly random: it follows a fixed sequence from a starting **seed**. `random.seed(42)` before your calls gives the
same "random" results every run, which is what you want when testing or when someone must reproduce your result. Use the
`secrets` module, not `random`, for passwords or tokens.

`statistics.median` is often a better "typical value" than `mean` when a few values are extreme: one 900,000-peso trip pulls the
mean of ten trips up a lot and the median hardly at all.

## Third-party packages and pip

Packages from outside the standard library must be **installed** first, usually from PyPI with `pip`:

```
pip install pandas matplotlib
```

In a notebook, use `%pip install pandas` in a cell: it installs into the environment the notebook is running in. Outside a notebook,
the question "which Python?" matters. Each environment (a conda env, a venv) has its own packages. A `ModuleNotFoundError` after
an install usually means you installed into one environment and run another. Check with `python -m pip --version`, which shows the
Python that pip belongs to. (This course installs nothing on your PC; Lumen's exercises use a fixed conda environment.)

## A first look at pandas and matplotlib

The course uses two popular packages to analyse a table and draw a chart:

```python
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("trips.csv")                 # a table (DataFrame); numbers are detected for you
print(df["budget"].mean())                    # the average of one column
cheap = df[df["budget"] < 30000]              # rows that match a condition
df.plot(x="city", y="budget", kind="bar")     # a bar chart from the table
plt.show()
```

You do not need to learn pandas this week: the AI/ML curriculum's week 3 covers it properly. Recognise the pattern instead: import
with an alias, load data in one call, select a column with `["name"]`, filter rows with a condition.

The course also shows BeautifulSoup for reading web pages. Before scraping a site, check its terms; many forbid it, and an API
(next lesson) is the proper way in when one exists.

> **Takeaway:** a `.py` file is a module you can import. Learn the standard library's `math`, `random` (seed it to repeat results),
> `statistics` and `datetime`. Install packages with pip into the same environment you run, and import them with their usual alias.
