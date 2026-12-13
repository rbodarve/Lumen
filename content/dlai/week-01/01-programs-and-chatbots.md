---
id: w01-01-programs-and-chatbots
title: "Programs, chatbots and your first run"
week: 1
order: 1
minutes: 40
objectives:
  - explain what a program is and what the computer does with it
  - run a Python program and read its output
  - read a Python error message from the bottom up
  - use a chatbot to write code, and check that code before you trust it
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 1: What is computer programming?; Writing code with chatbots; Running your first program; How to succeed in coding"}
  - {id: think-python-3e, scope: "1.7 Debugging; 1.9.1 Ask a virtual assistant; 3.7 Tracebacks"}
  - {id: python-tutorial-312, scope: "Section 8.1 Syntax Errors, 8.2 Exceptions", page: 67}
verified: false
---
# Programs, chatbots and your first run

This course teaches Python with an AI chatbot at your side. Module 1 opens with three ideas: what a program is, how a chatbot can
help you write one, and how to run it. This lesson covers all three, plus the habit that matters most: **checking** code before you
trust it, whoever wrote it.

## What a program is

A **program** is a list of instructions that a computer carries out exactly, one after another, from top to bottom. The computer does
not guess what you meant. If the instruction says "print the word hello", it prints `hello`, even if you meant `Hello`.

```python
print("Hello, Lumen")
print(2 + 3)
```

Run this and you see two lines:

```
Hello, Lumen
5
```

`print` is a **function**: a named action. The value between the brackets is what it acts on. Text goes in quotes (`"Hello, Lumen"`).
A sum such as `2 + 3` does not, because Python should calculate it, not show it.

## Running code

In the course you run code in a **notebook** in the browser: a page of cells, where each cell runs when you press Shift+Enter. On
your own PC you can also save the code in a file such as `hello.py` and run it with `python hello.py`. Both run the same Python.
In Lumen's exercises you edit a file, save it, and press **Run checks**.

Two things are different in a notebook:

- The last line of a cell is shown even without `print`. In a `.py` file nothing appears unless you print it.
- Cells can run in any order. If a later cell uses a value from an earlier one you never ran, you get an error. When a notebook
  behaves strangely, restart it and run all cells from the top.

## Reading an error

Errors are normal. They are the computer telling you which instruction it could not carry out.

```python
print("Total:", 10 + "5")
```

```
Traceback (most recent call last):
  File "hello.py", line 1, in <module>
    print("Total:", 10 + "5")
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

Read it **from the bottom up**. The last line says what went wrong (a `TypeError`: you tried to add a number and text). The lines above
say where (file, line number, the code itself). Common first errors:

| error | usual cause |
|---|---|
| `SyntaxError` | a missing quote, bracket or colon: Python could not even read the line |
| `NameError: name 'Print' is not defined` | a typo, or wrong capital letters: Python is case-sensitive |
| `TypeError` | mixing types, for example a number plus text |
| `IndentationError` | spaces at the start of a line where none belong, or missing where they do |

## Writing code with a chatbot

The course uses a chatbot (ChatGPT, Claude, Gemini or the platform's own) as a helper. It is good at three jobs:

1. **Explaining** code or an error message line by line.
2. **Writing** a first version of a small program from a clear description.
3. **Debugging**: you paste the code *and* the full error, and ask what is wrong.

A chatbot is also confidently wrong at times. It may use a function that does not exist, ignore an edge case, or solve a slightly
different problem from the one you asked. So treat its code like code from a stranger:

- **Read it.** Can you say what each line does? If not, ask it to explain that line.
- **Run it.** Does it actually produce what you wanted?
- **Try an awkward input.** An empty list, a zero, a name with a space. Most bugs live there.

A good request names the language, the input, the output and an example: "Write Python that takes a list of prices and prints the
total with two decimals. For [1.5, 2.25] it should print 3.75." That is far better than "add up prices".

## How to succeed

The course's advice comes down to three habits:

- **Type the code yourself** instead of only reading it. Your fingers find mistakes your eyes skip.
- **Change one thing at a time** and run again, so you know which change did what.
- **Stay stuck for a short while, not a long one.** Try for about 15 minutes, then ask: a chatbot, the forum, a friend.

> **Takeaway:** a program is exact instructions run top to bottom. Read errors from the bottom up. Let a chatbot help, but read, run
> and test its code before you trust it.
