---
id: w01-06-dictionaries-and-decisions
title: "Dictionaries, comparisons and decisions"
week: 1
order: 6
minutes: 50
objectives:
  - store and look up data by key in a dictionary, and loop over its items
  - combine lists and dictionaries to describe records such as recipes or tasks
  - compare values with ==, !=, <, >, <=, >= and combine conditions with and, or, not
  - choose between actions with if, elif and else, and keep decisions in code rather than in a prompt
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 2: Prioritizing tasks with dictionaries and AI; Customizing recipes with lists, dictionaries and AI; Comparing data in Python; Helping AI make decisions"}
  - {id: think-python-3e, scope: "5.2-5.6 boolean expressions and conditionals; 10.1-10.6 Dictionaries"}
  - {id: python-tutorial-312, scope: "Section 5.5 Dictionaries", page: 45}
verified: false
---
# Dictionaries, comparisons and decisions

A list answers "what is item number 3?". Often you want "what is the priority of *this* task?" instead. A **dictionary** answers
that. The second half of the lesson lets the program **decide** what to do, with comparisons and `if`.

## Dictionaries

```python
priorities = {"write report": "high", "buy rice": "low", "email Ana": "medium"}
print(priorities["buy rice"])     # low
```

A dictionary holds **key: value** pairs in curly braces. You look up a value by its key, not by position. Keys are unique (usually
strings); values can be anything, including lists and other dictionaries.

```python
priorities["call the bank"] = "high"      # add a new pair, or replace the value if the key exists
del priorities["buy rice"]                # remove a pair
print("email Ana" in priorities)          # True: is this a key?
print(priorities.get("gym", "none"))      # none: a default instead of an error
```

`priorities["gym"]` raises a `KeyError` because there is no such key. `.get(key, default)` is the safe lookup when a key may be
missing.

Loop over keys and values together with `.items()`:

```python
for task, level in priorities.items():
    print(f"{task}: {level}")
```

## Records: lists of dictionaries

A dictionary describes one thing; a list of them describes many. This is how the course stores recipes and tasks, and how JSON data
from the web looks (week 2).

```python
recipe = {
    "name": "pancit",
    "ingredients": ["noodles", "cabbage", "carrot"],
    "minutes": 30,
}
recipe["ingredients"].append("calamansi")

tasks = [
    {"name": "write report", "minutes": 90, "priority": "high"},
    {"name": "buy rice", "minutes": 20, "priority": "low"},
]
print(tasks[1]["name"])   # buy rice: index into the list, then key into the dictionary
```

## Comparing values

| operator | means | `5 ... 3` |
|---|---|---|
| `==` | equal | `False` |
| `!=` | not equal | `True` |
| `<`, `>` | less, greater | `False`, `True` |
| `<=`, `>=` | at most, at least | `False`, `True` |

A comparison gives a **boolean**: `True` or `False`. Note `==` (compare) versus `=` (assign). Strings compare letter by letter and
case-sensitively: `"Rice" == "rice"` is `False`, so compare `a.lower() == b.lower()` when case should not matter.

Combine conditions with `and` (both), `or` (at least one) and `not` (the opposite):

```python
task = tasks[0]
quick = task["minutes"] <= 30 and task["priority"] != "low"
```

## Making decisions with if

```python
if task["priority"] == "high":
    print("Do it today")
elif task["minutes"] <= 15:
    print("Do it in a spare moment")
else:
    print("Schedule it")
```

Python checks the conditions top to bottom and runs only the **first** branch whose condition is true. `elif` and `else` are
optional. As with loops, the colon and the indentation mark what belongs to each branch.

Order matters: put the most specific condition first. With `if minutes <= 60` above `elif minutes <= 15`, the second branch can never
run.

## Helping AI make decisions

In the course, a model sorts or rates tasks, and Python code then acts on the result. A useful division of labour:

- Let the model do what needs language: summarise a task, suggest steps, guess a category from free text.
- Let **code** do what needs exactness: compare numbers, apply a fixed rule, filter a list.

A rule such as "anything under 30 minutes counts as quick" belongs in an `if`, not in a prompt. Code applies it the same way every
time; a model might not. And when a model's answer feeds a decision, check it first: `if level in ("high", "medium", "low"):`
guards against an answer like `"High!"` or `"It depends"`.

> **Takeaway:** a dictionary maps keys to values; `.get` avoids a `KeyError`. Lists of dictionaries describe records. Comparisons
> give `True` or `False`, and `if`/`elif`/`else` runs the first true branch. Put exact rules in code and check model answers before
> acting on them.
