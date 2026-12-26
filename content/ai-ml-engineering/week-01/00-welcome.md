---
id: w01-00-welcome
title: "Welcome: how this course works"
week: 1
order: 0
minutes: 15
objectives:
  - know how a study day is structured in Lumen
  - run a first line of Python
  - read a formula written in math notation
sources:
  - {id: think-python-3e, scope: "Chapter 1 (read after this lesson)"}
  - {id: python-tutorial-312, scope: "Section 3.1 (Python as a calculator)", page: 13}
verified: true
---
# Welcome: how this course works

Over the next 12 weeks (plus a buffer week) you'll go from your first line of Python to building and
evaluating AI applications. This short lesson shows how to use Lumen; the real work starts in lesson 1.

## How a lesson works

- **Read** the lesson. At the top you'll find what you'll be able to do afterwards, and the **sources**
  it's based on. `open` or `open p. N` jumps straight to the right place in the book.
- **Exercises** are at the end. Try each one before opening a hint, and look at the solution last.
  Exercises marked *auto-checked* have a **Create my file** button: edit that file in any editor, then
  press **Run checks** to see what works. When you finish an exercise, press **✓ Done** or
  **Needed the solution**; both are fine, and they help Lumen spot weak topics.
- **Take the quiz** (toolbar), then press **Mark complete**. The lesson's flashcards then join
  **Review cards**, which schedules them so you see each one just before you'd forget it.
- Found a mistake or something confusing? **Report a problem**. It's collected for the next content update.
- The **home page** shows your pace, streak, study time, and any weak topics with a button to practise them.

## This week

Six lessons: running Python and its value types, variables and strings, decisions, loops, functions,
and a first look at lists, dictionaries and error messages. The week page (click *Week 1*) lists the
core outside resources: Think Python chapters 1-6 and parts of the official Python Tutorial.

## A study day

Each day has about three hours, split roughly like this:

| Part | Time |
|---|---|
| Read the lesson | ~40 min |
| Core resources for the week | ~60 min |
| Exercises | ~50 min |
| Quizzes and flashcards | ~30 min |

Lessons explain the idea in plain words first, then show it in code, then point you to the
exact part of a source where you can go deeper.

## Your first line of Python

Open a terminal (PowerShell or Git Bash), start Python inside the `datasci` environment, and type:

```python
name = "Lumen"
print(f"Hello from {name}!")   # prints: Hello from Lumen!
```

A **variable** (`name`) is a label that points to a value. `print()` shows a value on the screen.
The `f` before the quotes makes an *f-string*: anything inside `{ }` is replaced by its value.

## Reading math

Later weeks use a little math notation. For example, the **mean** (average) of $n$ numbers
$x_1, x_2, \dots, x_n$ is written

$$\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$$

which says: add up all the numbers, then divide by how many there are. In Python:

```python
xs = [4, 8, 15, 16, 23, 42]
mean = sum(xs) / len(xs)
print(mean)   # 18.0
```

!!! note "Try it"
    Change the numbers in `xs` and predict the mean before you run the code.

When you're done, press **Mark complete** above (or Ctrl+D).
