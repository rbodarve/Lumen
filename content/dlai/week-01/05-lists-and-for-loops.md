---
id: w01-05-lists-and-for-loops
title: "Lists and for loops: working through a task list"
week: 1
order: 5
minutes: 45
objectives:
  - create a list, read items by index (including negative indexes) and slices
  - change a list with append, insert, remove and by assignment
  - repeat an action for each item with a for loop, and with range
  - build one prompt per item, and collect results in a new list
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 2: Completing a task list with AI; Repeating tasks with for loops"}
  - {id: think-python-3e, scope: "3.4 Repetition; 9.1-9.7 Lists"}
  - {id: python-tutorial-312, scope: "Section 4.2 for Statements, 4.3 The range() Function", page: 23}
  - {id: python-tutorial-312, scope: "Section 5.1 More on Lists", page: 39}
verified: false
---
# Lists and for loops: working through a task list

Module 2 of the course is about **automating**: doing the same thing to many items without writing it many times. The two tools
are the **list**, which holds many values under one name, and the **for loop**, which runs code once per item.

## Lists

```python
tasks = ["write report", "email Ana", "buy rice"]
print(len(tasks))   # 3
print(tasks[0])     # write report
print(tasks[-1])    # buy rice
```

Square brackets make a list; commas separate the items. Items can be any type, and a list can be empty: `[]`.

**Indexes start at 0.** The first item is `tasks[0]` and the last of three is `tasks[2]`. `tasks[3]` raises an `IndexError`.
Negative indexes count from the end: `tasks[-1]` is the last item, whatever the length.

A **slice** takes part of a list: `tasks[0:2]` gives the items at 0 and 1, not 2. The end is excluded, so `tasks[0:2]` has
2 - 0 = 2 items. `tasks[:2]` and `tasks[1:]` leave out a side to mean "from the start" or "to the end".

## Changing a list

Unlike strings, lists can be changed in place:

```python
tasks.append("call the bank")   # add at the end
tasks.insert(0, "breakfast")    # add at index 0
tasks.remove("email Ana")       # remove the first item equal to this
tasks[1] = "write the report"   # replace the item at index 1
```

`append` changes the list and returns `None`. So `tasks = tasks.append("x")` throws your list away, which is the list version of
the string-method mistake in lesson 4.

## The for loop

```python
for task in tasks:
    print(f"To do: {task}")
```

Read it as "for each task in tasks, do the indented lines". The variable `task` takes each item in turn. The colon at the end of the
first line and the **indentation** (4 spaces) of the body are required: they tell Python which lines repeat. Lines after the loop,
back at the left margin, run once when the loop is done.

`range(n)` gives the numbers 0 to n − 1, for when you need a counter:

```python
for i in range(3):
    print(i)        # 0, 1, 2
```

To number items, `enumerate` gives the index and the item together: `for i, task in enumerate(tasks, start=1):`.

## Collecting results

A very common pattern: start with an empty list, and append one result per item.

```python
prompts = []
for task in tasks:
    prompts.append(f"Give me three short steps to {task}.")
```

In the course, the loop body sends each prompt to the model and appends each answer, so one loop handles a whole task list. The
same pattern adds up numbers, with a total that starts at 0 and grows by `+=` inside the loop.

## Common loop bugs

- **The result line inside the loop.** If `print(total)` is indented, it prints after every item instead of once at the end.
- **Starting the total inside the loop.** `total = 0` inside the body resets it on every pass.
- **Changing a list while looping over it.** Removing items from `tasks` inside `for task in tasks` skips items. Build a new list
  instead.
- **Off by one.** `range(1, 5)` gives 1, 2, 3, 4: the end is excluded, as in slices.

## A word on cost

A loop that calls a model makes one paid (or rate-limited) request per item. Ten items is fine; ten thousand is a bill. Test the loop
on the first two or three items, `tasks[:3]`, before you run it on everything.

> **Takeaway:** a list holds many items, indexed from 0 (and from −1 at the end). A for loop runs its indented body once per item.
> Start an empty list or a zero total before the loop and grow it inside.
