---
id: w01-03-variables-and-prompts
title: "Variables, and building prompts with them"
week: 1
order: 3
minutes: 40
objectives:
  - create, read and change variables, and choose clear names
  - update a variable from its own value with += and similar operators
  - build an LLM prompt from variables with an f-string
  - write a multi-line prompt with triple quotes
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 1: Variables; Building LLM prompts with variables"}
  - {id: think-python-3e, scope: "2.1 Variables; 2.3 Variable names; 7.3 Updating variables"}
  - {id: python-tutorial-312, scope: "Section 3.1.2 Text (triple quotes)", page: 15}
verified: false
---
# Variables, and building prompts with them

A **variable** is a name for a value. Once a value has a name, you can use it in many places, and change it in one. This is what
turns a fixed prompt into a reusable one: write the prompt once, and fill in different data each time.

## Creating and using a variable

```python
name = "Ana"
age = 24
print(f"{name} is {age}")   # Ana is 24
```

`=` means **assign**: compute the value on the right, then attach the name on the left to it. It is not the `=` of mathematics.
The line `age = age + 1` is nonsense in algebra but normal in Python: take the current age, add 1, store it under the same name.

```python
age = age + 1     # 25
age += 1          # the same, shorter: 26
total = 0
total += 12.5     # also works with -=, *=, /=
```

Python runs top to bottom, so a variable must be assigned **before** a line uses it. Using it earlier raises a `NameError`.

## Naming rules and good names

Rules: letters, digits and `_`; no spaces; not starting with a digit; case matters (`Name` and `name` are two variables). Python's
**keywords**, such as `if` and `for`, cannot be names: you get a `SyntaxError`. Built-in names such as `print` and `list` can be
reused, but then you lose the original, so avoid them.

Good names say what the value **means**: `nights`, `price_per_night`, `guest_name`. Python style uses lowercase words joined by `_`
(snake_case). Avoid `x`, `data2` or `temp` for anything that lives longer than a line or two: you will not remember what they
held next week, and neither will a chatbot reading your code.

## Variables hold the value, not the formula

```python
price = 100
nights = 3
total = price * nights   # 300
price = 120
print(total)             # still 300
```

`total` was computed once, from the values at that moment. Changing `price` later does not recompute it. If you want the new total,
run the calculation again (lesson 4 turns such a calculation into a function you can call).

## Building a prompt from variables

In the course, Andrew Ng sends prompts to a language model with a helper function. The prompt itself is just an f-string:

```python
dish = "adobo"
diet = "vegetarian"
people = 4
prompt = f"Suggest a {diet} version of {dish} for {people} people. List the ingredients first."
```

Change `dish` to `"sinigang"` and the same line gives a new prompt. That is the whole idea: the **template** stays, the **data**
changes. Later in the course this becomes a loop that builds one prompt per item in a list.

Keep each piece of data in its own variable instead of one long string. You can then check each piece, reuse it in other prompts,
and see at a glance what the prompt depends on.

## Multi-line prompts

Long prompts read better over several lines. Triple quotes keep the line breaks:

```python
prompt = f"""You are a helpful cooking assistant.
Suggest a {diet} version of {dish} for {people} people.
Answer with:
- a list of ingredients
- numbered steps"""
```

The `f` still goes before the first quote. Everything between the triple quotes, including the line breaks and any spaces at the
start of lines, becomes part of the string.

## What a prompt variable cannot do

A variable makes a prompt **reusable**, not **correct**. If `people` is `"four"` or `-2`, the f-string happily builds a strange
prompt. Check data that comes from a user or a file before it goes into a prompt (lesson 6 shows how with `if`).

> **Takeaway:** `=` attaches a name to a value; the value is computed once. Clear names say what a value means. A prompt is an
> f-string template filled from variables, and triple quotes let it span several lines.
