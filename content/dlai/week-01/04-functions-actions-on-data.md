---
id: w01-04-functions-actions-on-data
title: "Functions: actions on data"
week: 1
order: 4
minutes: 40
objectives:
  - call a function with arguments and use what it returns
  - tell a function that returns a value from one that only prints
  - use len, round, str, int, float, and string methods such as upper and split
  - write a small function with def and return
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 1: Functions: Actions on Data; Building LLM prompts with variables (the helper functions)"}
  - {id: think-python-3e, scope: "2.7 Arguments; 3.1-3.3 functions; 6.1 return values; 6.2 And some have None; 8.3 Strings are immutable; 8.5 String methods"}
verified: false
---
# Functions: actions on data

A **function** is a named action. You have used one since the first lesson: `print`. This lesson shows how to call functions, how
to use what they give back, and how to write a tiny one of your own.

## Calling a function

```python
name = "Andrew Ng"
n = len(name)          # 9: the number of characters, space included
print(round(3.14159, 2))   # 3.14
```

The pattern is `name(arguments)`. **Arguments** go between the brackets, separated by commas. A function can take none (`print()`
prints an empty line), one (`len(name)`) or several (`round(3.14159, 2)`).

Useful built-in functions:

| function | does | example | result |
|---|---|---|---|
| `len(x)` | length of a string or list | `len("hello")` | `5` |
| `round(x, n)` | round to n decimals | `round(2.675, 1)` | `2.7` |
| `type(x)` | the type of a value | `type(3.0)` | `<class 'float'>` |
| `str(x)`, `int(x)`, `float(x)` | convert | `int("12")` | `12` |
| `max(a, b, ...)`, `min(...)` | largest, smallest | `max(3, 9, 4)` | `9` |

## Return a value, or just print it?

This difference trips up almost every beginner, and the course's two helper functions show it clearly. The course gives you
`print_llm_response(prompt)`, which sends the prompt to a model and **prints** the answer, and `get_llm_response(prompt)`, which
**returns** the answer so you can store it.

```python
print_llm_response("Name a fruit")              # shows: Mango
answer = get_llm_response("Name a fruit")      # shows nothing...
print(answer.upper())                           # ...until you use it: MANGO
```

Printing is for **people**: the text goes to the screen and is gone. Returning is for **the program**: the value comes back to the
line that called the function, where you can store it, change it or pass it on. A function that only prints gives back `None`, so
`x = print("hi")` leaves `x` as `None`.

Rule of thumb: if you will use the result in more code, you need the returning version.

(Lumen has no AI inside and runs offline. The exercises use plain Python stand-ins in place of the model.)

## Methods: functions that belong to a value

Some functions are attached to a type and are called with a dot:

```python
city = "  quezon city "
print(city.strip())          # "quezon city": spaces removed from both ends
print(city.strip().title())  # "Quezon City"
print("a,b,c".split(","))    # ['a', 'b', 'c']: a list (lesson 5)
print("tea".replace("t", "p"))  # "pea"
```

String methods **return a new string**. They never change the original, because strings cannot be changed in place. So
`city.upper()` on its own line does nothing useful: write `city = city.upper()` to keep the result.

## Calls inside calls

The value a function returns can go straight into another call. Python works from the inside out:

```python
print(len("Lumen".upper()))   # upper -> "LUMEN", len -> 5, print shows 5
```

## Writing your own function

`def` defines a function. The indented lines are its **body**; `return` sends a value back.

```python
def nights_cost(nights, price):
    return nights * price

print(nights_cost(3, 2450))   # 7350
```

`nights` and `price` are **parameters**: names for the arguments given in each call. The body only runs when the function is
called. Week 2 (module 3 of the course) turns larger blocks of code into functions like this.

> **Takeaway:** call a function as `name(arguments)`. Returning gives the value back to your code; printing only shows it.
> String methods return new strings. `def` and `return` make your own functions.
