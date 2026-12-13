---
id: w01-03-making-decisions
title: "Making decisions: booleans and if"
week: 1
order: 3
minutes: 40
objectives:
  - write comparisons and combine them with and, or, not
  - predict which values count as true or false
  - choose between paths with if, elif and else
  - avoid the classic = vs == mix-up
sources:
  - {id: think-python-3e, scope: "Chapter 5 (5.1-5.7: modulus, boolean expressions, logical operators, if/else, chained and nested conditionals)"}
  - {id: python-tutorial-312, scope: "Section 4.1 if Statements", page: 23}
verified: true
---
# Making decisions: booleans and if

So far every line of a program runs, top to bottom. Real programs need to **choose**: charge
shipping only under a certain total, warn if a value is out of range, label a score. That needs
questions whose answer is yes or no.

Deciding what runs next — this lesson's `if`/`elif`/`else`, and the loops in the next one — is called
**control flow**: the order in which statements execute, rather than the data they work on. You'll meet
the term constantly, and it means nothing more complicated than that.

## Booleans and comparisons

The type `bool` has exactly two values: `True` and `False` (capitalised). Comparisons produce them:

| Operator | Means | Example | Result |
|---|---|---|---|
| `==` | equal to | `3 == 3` | `True` |
| `!=` | not equal to | `3 != 4` | `True` |
| `<` `>` | less / greater than | `2 > 5` | `False` |
| `<=` `>=` | at most / at least | `5 <= 5` | `True` |

!!! note "`=` is not `==`"
    `x = 5` **assigns**; `x == 5` **asks** "is x equal to 5?". Writing `if x = 5:` is a `SyntaxError`,
    which is Python helping you catch the mix-up.

Python lets you chain comparisons the way you would on paper: `0 <= score <= 100`.

Strings compare too: `"apple" == "Apple"` is `False` (case matters), and `<` compares alphabetically,
character by character, with all capitals sorting before all lowercase letters.

## Combining conditions: and, or, not

- `a and b` is `True` only if **both** are true.
- `a or b` is `True` if **at least one** is true.
- `not a` flips `True` and `False`.

```python
age, has_ticket = 17, True
age >= 18 and has_ticket   # False: not old enough
age >= 18 or has_ticket    # True: has a ticket
not has_ticket             # False
```

Python stops as soon as the answer is known ("short-circuiting"): in `x != 0 and 10 / x > 1`,
the division never runs when `x` is 0, so there's no division-by-zero error.

## Truthiness

`if` accepts any value, not just booleans. These count as **false**: `False`, `0`, `0.0`, the empty
string `""`, and empty collections like `[]` and `{}`, plus `None`. **Everything else counts as true.**
So `if name:` means "if name isn't empty".

## if, elif, else

```python
temperature = 31

if temperature >= 35:
    print("Dangerously hot")
elif temperature >= 28:
    print("Hot")
elif temperature >= 18:
    print("Pleasant")
else:
    print("Cool")
```

How it runs:

1. Python tests the conditions **in order** and runs the block of the **first** one that's true.
2. The remaining branches are skipped, even if they'd also be true. Here only "Hot" prints.
3. `else` runs if nothing above matched. `elif` and `else` are both optional.

Because the first match wins, **order matters**: put the most specific or highest threshold first.
If `>= 18` came first, 31 would print "Pleasant".

**Indentation is the syntax.** The indented lines (4 spaces by convention) are the block that belongs
to the `if`. When the indentation ends, so does the block. Mixing tabs and spaces or indenting
inconsistently gives an `IndentationError`.

## Nested conditions

You can put an `if` inside another, but two levels quickly get hard to read. Often `and` says the
same thing more clearly:

```python
# nested
if age >= 18:
    if has_ticket:
        print("Enter")

# flatter and clearer
if age >= 18 and has_ticket:
    print("Enter")
```

## A useful pattern: even or odd

`%` from lesson 1 combines with `if`:

```python
n = 7
if n % 2 == 0:
    print("even")
else:
    print("odd")
```

## Summary

- Comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`) give `True` or `False`; chain them like `0 <= x <= 10`.
- `and`, `or`, `not` combine conditions; evaluation stops early when the answer is known.
- `0`, `""`, empty collections and `None` count as false; everything else as true.
- `if` / `elif` / `else`: the first true branch runs, and the rest are skipped, so order your tests.
- Blocks are defined by indentation.

**Read next:** Think Python chapter 5, sections 5.1-5.7 (recursion, 5.8 onward, is optional: this course doesn't need it).
