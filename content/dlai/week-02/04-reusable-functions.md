---
id: w02-04-reusable-functions
title: "Turning code blocks into reusable functions"
week: 2
order: 4
minutes: 45
objectives:
  - turn a working block of code into a function with parameters and a return value
  - give parameters default values and call functions with keyword arguments
  - explain local scope, and why a function should not rely on outside variables
  - build a larger task, such as a multi-city itinerary, from small functions
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 3: Turning code blocks into reusable functions; Creating detailed itineraries for multiple cities"}
  - {id: think-python-3e, scope: "3.2 Parameters; 3.5 Variables and parameters are local; 3.8 Why functions?"}
  - {id: python-tutorial-312, scope: "Section 4.9 More on Defining Functions (defaults, keyword arguments, docstrings)", page: 31}
verified: false
---
# Turning code blocks into reusable functions

Week 1 used `def` for small functions. This lesson is about the moment you need one: you wrote some code that works for one city,
and now you want it for every city. Copy-pasting the block five times gives five places to fix each bug. A function gives one.

## From a block to a function

Here is a block that works for Kyoto:

```python
city = "Kyoto"
days = 4
prompt = f"Plan a {days}-day trip to {city}. One activity per day."
print(prompt)
```

Three steps turn it into a function:

1. **Wrap it** in `def` and indent it.
2. **Turn the values that change into parameters.** Here: `city` and `days`.
3. **Return the result** instead of printing it, so the caller decides what to do with it.

```python
def itinerary_prompt(city, days):
    return f"Plan a {days}-day trip to {city}. One activity per day."

for city, days in [("Kyoto", 4), ("Hanoi", 3)]:
    print(itinerary_prompt(city, days))
```

Name a function after what it **does** or **returns**, with a verb or a noun phrase: `itinerary_prompt`, `load_trips`,
`count_words`. A one-line **docstring** under the `def` line, in triple quotes, says what it is for and shows up in `help()`.

## Defaults and keyword arguments

A parameter can have a **default value**, used when the caller leaves it out:

```python
def itinerary_prompt(city, days, style="relaxed"):
    return f"Plan a {style} {days}-day trip to {city}. One activity per day."

itinerary_prompt("Kyoto", 4)                    # style is "relaxed"
itinerary_prompt("Kyoto", 4, style="packed")    # a keyword argument
itinerary_prompt(days=4, city="Kyoto")          # any order with keywords
```

Parameters with defaults come after those without. Keyword arguments make calls readable: `style="packed"` says more than a bare
`"packed"` in third position.

One trap: never use a list or dictionary as a default (`def f(items=[])`). The same list is reused across calls and grows. Use
`items=None` and create the list inside.

## Scope: what a function can see

Names created inside a function (parameters, and variables assigned in the body) are **local**: they exist only while the function
runs and are invisible outside it.

```python
def total_cost(nights, price):
    total = nights * price
    return total

total_cost(3, 2450)
print(total)    # NameError: total only existed inside the function
```

A function *can* read a variable from outside, but it should not depend on one. If `itinerary_prompt` used an outside `budget`
variable, its result would change when some other line changed `budget`, which is hard to spot. Pass everything a function needs as
a parameter. Then its result depends only on its arguments, and it is easy to test.

## Building up from small functions

The course's multi-city planner reads destinations, builds a prompt for each, gets a plan, and puts the plans together. Each step is
its own small function:

```python
def load_trips(path): ...            # lesson 3
def itinerary_prompt(trip): ...      # one prompt
def plan_all(trips):                 # uses the one above
    return [itinerary_prompt(t) for t in trips]
```

Small functions each do one thing, are easy to name, and can be tested one by one. When a plan looks wrong, you can check the prompt
on its own before blaming the model.

> **Takeaway:** when you would copy a block, make it a function: changing values become parameters, the result is returned.
> Defaults and keyword arguments keep calls short and readable. Pass in everything a function needs, and build big tasks from small
> functions.
