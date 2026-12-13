---
id: w01-04-loops
title: "Repeating with loops"
week: 1
order: 4
minutes: 45
objectives:
  - repeat work with for loops over ranges and strings
  - use range(start, stop, step) correctly
  - build results with the accumulator pattern (sums, counts, new strings)
  - write while loops that always stop, and use break and continue
sources:
  - {id: think-python-3e, scope: "Section 3.4 Repetition (for loops)"}
  - {id: python-tutorial-312, scope: "Section 4.2 for Statements", page: 23}
  - {id: python-tutorial-312, scope: "Section 4.3 The range() Function", page: 24}
  - {id: python-tutorial-312, scope: "Section 4.4 break and continue", page: 25}
  - {id: python-tutorial-312, scope: "Section 3.2 First Steps Towards Programming (a while loop)", page: 20}
verified: true
---
# Repeating with loops

Computers are good at doing the same thing many times without getting bored or making mistakes.
A **loop** runs a block of code repeatedly. Python has two kinds: `for`, when you know what to go
through, and `while`, when you repeat until something changes.

## for loops

A `for` loop takes each item of a sequence in turn and runs the block once per item:

```python
for letter in "cat":
    print(letter)
# c
# a
# t
```

The loop variable (`letter`) is a normal variable that gets the next item each time around.

### range: counting

`range` produces a sequence of whole numbers, which is how you repeat something *n* times:

| Call | Numbers | Note |
|---|---|---|
| `range(5)` | 0, 1, 2, 3, 4 | starts at 0, **stops before** 5 |
| `range(2, 6)` | 2, 3, 4, 5 | start, stop (excluded) |
| `range(0, 10, 3)` | 0, 3, 6, 9 | third number = step |
| `range(5, 0, -1)` | 5, 4, 3, 2, 1 | counting down |

It's the same "stop is excluded" rule as slicing: `range(n)` gives exactly `n` numbers.

```python
for i in range(3):
    print("Hip hip hooray!")   # prints 3 times
```

## The accumulator pattern

Most useful loops **build up a result** step by step. You start a variable before the loop and
update it inside:

```python
total = 0                    # 1. start with a neutral value
for n in range(1, 101):
    total += n               # 2. update it each time around
print(total)                 # 3. use it after the loop: 5050
```

The same shape counts, collects and builds text:

```python
word = "banana"
count = 0
for ch in word:
    if ch == "a":
        count += 1           # counting: start at 0, add 1 when something matches
print(count)                 # 3

shout = ""
for ch in "hello":
    shout += ch.upper() + "!"  # building a string: start with "" and add to it
print(shout)                   # H!E!L!L!O!
```

Pick the starting value carefully: `0` for sums and counts, `1` for products, `""` for strings.

## while loops

A `while` loop repeats **as long as** a condition is true. It's the right tool when you don't know
in advance how many repetitions you need:

```python
amount = 1000.0
years = 0
while amount < 2000:        # repeat until the money has doubled
    amount *= 1.07          # 7% growth per year
    years += 1
print(years)                # 11
```

Every `while` loop needs something inside it that eventually makes the condition false. Here that's
`amount *= 1.07`: without it, `amount` stays at 1000 and the loop runs forever. (Without `years += 1` the
loop would still stop, but the count would be wrong.) If a loop never ends, press **Ctrl+C** to stop it.
Lumen's checks stop your code after a time limit for the same reason: 20 seconds, unless you change it in Settings.

## break and continue

- `break` leaves the loop immediately.
- `continue` skips the rest of this round and goes on to the next item.

```python
for n in range(1, 20):
    if n % 7 == 0:
        print("first multiple of 7:", n)
        break               # stop searching

for ch in "a-b-c":
    if ch == "-":
        continue            # skip the dashes
    print(ch)               # a, b, c
```

Use them sparingly. A loop whose stopping rule is visible in its `while` condition is usually easier to read.

## Loops inside loops

A loop can contain another loop. The inner one runs completely for each round of the outer:

```python
for row in range(1, 4):
    line = ""
    for col in range(1, 4):
        line += f"{row * col:4}"   # :4 pads each number to width 4
    print(line)
#    1   2   3
#    2   4   6
#    3   6   9
```

## Summary

- `for item in sequence:` runs the block once per item; `range(start, stop, step)` stops **before** stop.
- Accumulator: start a variable before the loop, update it inside, use it after.
- `while condition:` repeats until the condition is false, so make sure something changes it.
- `break` exits a loop; `continue` skips to the next round. Ctrl+C stops a runaway loop.

**Read next:** Think Python 3.4, and the Python Tutorial sections 4.2-4.4 on `for`, `range`, `break` and `continue`.
