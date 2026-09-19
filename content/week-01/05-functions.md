---
id: w01-05-functions
title: "Functions"
week: 1
order: 5
minutes: 45
objectives:
  - define functions with parameters and call them with arguments
  - know the difference between returning a value and printing it
  - explain why variables inside a function are local
  - use default values, keyword arguments and docstrings
  - build a function in small, tested steps
sources:
  - {id: think-python-3e, scope: "Chapter 3 (3.1-3.5, 3.8) and Chapter 6 (6.1-6.4 return values, None, incremental development); 4.8 Docstrings"}
  - {id: python-tutorial-312, scope: "Section 4.7 Defining Functions", page: 29}
  - {id: python-tutorial-312, scope: "Section 4.8 More on Defining Functions (defaults, keyword arguments, docstrings)", page: 31}
verified: false
---
# Functions

A **function** is a named piece of code that does one job. You've been *using* functions all week:
`print`, `len`, `round`, `int`. Now you'll write your own. Functions let you name an idea once and
reuse it everywhere, test it on its own, and read your program as a set of meaningful steps.

## Defining and calling

```python
def greet(name):
    """Return a friendly greeting for name."""
    return f"Hello, {name}!"

message = greet("Ada")
print(message)            # Hello, Ada!
print(greet("Alan"))      # Hello, Alan!
```

- `def` starts a definition, followed by the function's name and its **parameters** in parentheses.
- The indented block is the **body**. Defining a function doesn't run it; **calling** it (`greet("Ada")`) does.
- The values you pass in a call are **arguments**. Each call gives the parameter (`name`) a new value.

## return versus print

This is the single most important distinction in this lesson.

- `return value` **hands a value back** to whoever called the function. The caller can store it,
  use it in a calculation, or pass it on. `return` also ends the function immediately.
- `print(value)` just **shows** text on the screen. Nothing is handed back.

```python
def area_returns(w, h):
    return w * h

def area_prints(w, h):
    print(w * h)

total = area_returns(3, 4) + area_returns(1, 2)   # 14: works
broken = area_prints(3, 4)                        # shows 12, but broken is None
```

A function that finishes without `return` gives back the special value **`None`**, which means "nothing".
If you ever see `None` where you expected a number, look for a missing `return`.

**Rule of thumb:** functions that compute something should `return` it. Leave printing to the code
that uses the result. That's also what makes functions checkable: Lumen's checks call your function
and look at what it returns.

## Local variables

Parameters and variables created inside a function are **local**: they exist only while that call
runs and are invisible outside.

```python
def double(x):
    result = x * 2
    return result

double(5)
print(result)   # NameError: result only existed inside double
```

This is a feature: each function is a sealed box, so a variable named `result` in one function
can't accidentally clash with a `result` somewhere else.

## Defaults, keyword arguments and docstrings

A parameter can have a **default value**, used when the caller leaves it out:

```python
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"

greet("Ada")                     # 'Hello, Ada!'
greet("Ada", "Good morning")     # 'Good morning, Ada!'
greet("Ada", greeting="Hi")      # 'Hi, Ada!': a keyword argument, named explicitly
```

Keyword arguments make calls self-explanatory: `round(3.14159, ndigits=2)` says more than `round(3.14159, 2)`.

The string on the first line of the body is a **docstring**: it documents what the function does.
`help(greet)` shows it. Write one line saying what goes in and what comes out.

## Functions calling functions

Small functions combine into bigger ones:

```python
def c_to_f(c):
    """Convert degrees Celsius to Fahrenheit."""
    return c * 9 / 5 + 32

def describe(c):
    """Describe a Celsius temperature in both scales."""
    return f"{c} °C is {c_to_f(c):.1f} °F"

print(describe(30))   # 30 °C is 86.0 °F
```

## Building a function step by step

When a function feels hard, don't write it all at once. **Incremental development**:

1. Write the `def` line and a `return` of a placeholder. Call it with a simple example.
2. Add one small piece; print intermediate values to see what's happening.
3. Run it again after every change. When it works, remove the debugging prints.

Small steps mean that when something breaks, you know it was the last few lines you touched.

## Summary

- `def name(parameters):` plus an indented body; calling runs it with arguments.
- `return` hands a value back and ends the function; without it you get `None`.
- Variables inside a function are local to each call.
- Defaults (`greeting="Hello"`) make parameters optional; keyword arguments name them at the call.
- Give every function a one-line docstring, and build complicated ones in small, tested steps.

**Read next:** Think Python chapters 3 and 6, and the Python Tutorial sections 4.7-4.8.
