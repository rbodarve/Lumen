---
id: w01-02-variables-and-strings
title: "Variables and strings"
week: 1
order: 2
minutes: 45
objectives:
  - store values in variables and update them
  - choose clear, valid variable names
  - index, slice and measure strings
  - use common string methods and f-strings to build text
sources:
  - {id: think-python-3e, scope: "Chapter 2 (2.1-2.8 variables, names, statements, print, comments); 1.4 Strings"}
  - {id: python-tutorial-312, scope: "Section 3.1.2 Text", page: 15}
  - {id: python-tutorial-312, scope: "Section 7.1.1 Formatted string literals", page: 60}
verified: false
---
# Variables and strings

## Variables: names for values

A **variable** is a name that refers to a value. You create one with `=`, the **assignment** operator:

```python
price = 4.5
quantity = 3
total = price * quantity
print(total)   # 13.5
```

Read `=` as "now refers to", not "equals". The right-hand side is worked out first, then the
name on the left is pointed at the result. That's why this is fine:

```python
count = 10
count = count + 1   # take the current value (10), add 1, point count at 11
count += 1          # shorthand for the same thing; count is now 12
```

`+=`, `-=`, `*=` and `/=` all work the same way.

A variable only refers to a value, so if you change the variable, other variables that got their
value from it earlier don't change:

```python
a = 5
b = a     # b refers to 5
a = 99    # a now refers to 99; b still refers to 5
```

## Naming rules and style

- Names may contain letters, digits and underscores, but **can't start with a digit**.
- They're case-sensitive: `total` and `Total` are different variables.
- A few words are reserved by Python (`if`, `for`, `def`, `class`, `True`, ...) and can't be names.
- Style: use `lower_case_with_underscores` and names that say what the value *means*:
  `seconds_per_day` beats `x` or `spd`. You'll read code far more often than you write it.

## Strings: text in quotes

A **string** (`str`) is a sequence of characters. Single or double quotes both work;
triple quotes allow several lines:

```python
city = "Manila"
motto = 'Keep learning'
poem = """Line one
Line two"""
```

Useful operations:

```python
len(city)            # 6: number of characters
"Hi" + " " + city    # 'Hi Manila': + joins (concatenates) strings
"-" * 10             # '----------': * repeats
"nil" in city        # True: is this text inside?
```

### Indexing and slicing

Each character has a position (**index**), **starting at 0**. Negative indexes count from the end.

```text
 M   a   n   i   l   a
 0   1   2   3   4   5
-6  -5  -4  -3  -2  -1
```

```python
city[0]      # 'M'   first character
city[-1]     # 'a'   last character
city[0:3]    # 'Man' slice: from index 0 up to (not including) 3
city[2:]     # 'nila' from 2 to the end
city[:2]     # 'Ma'  from the start up to 2
```

The "up to but not including" rule means `s[a:b]` has `b - a` characters, and `s[:k] + s[k:]`
always gives back the whole string.

Strings are **immutable**: you can't change a character in place (`city[0] = "m"` is an error).
Instead you build a new string, for example `"m" + city[1:]`.

### String methods

A **method** is a function that belongs to a value, called with a dot. None of these change the
original string; each returns a new one:

```python
name = "  ada lovelace  "
name.strip()              # 'ada lovelace'  remove spaces at both ends
name.strip().title()      # 'Ada Lovelace'  capitalise each word
"ADA".lower()             # 'ada'
"a-b-c".replace("-", "+") # 'a+b+c'
"one two three".split()   # ['one', 'two', 'three']  (a list; lesson 6)
"lovelace".find("love")   # 0   position where it starts (-1 if missing)
```

Chaining methods (`name.strip().title()`) works because each returns a new string.

## f-strings: putting values into text

Joining pieces with `+` gets clumsy and needs `str()` everywhere. An **f-string** is simpler:
put `f` before the quotes and write expressions inside `{ }`:

```python
name, hours = "Ada", 2.5
print(f"{name} studied {hours} hours")            # Ada studied 2.5 hours
print(f"{name} studied {hours * 60:.0f} minutes") # Ada studied 150 minutes
price = 1234.5
print(f"Total: {price:,.2f}")                     # Total: 1,234.50
```

After a `:` you can give a **format**: `.2f` means two decimal places, `,` adds thousands separators.

## Reading input (just so you've seen it)

`input("Your name? ")` pauses, lets the user type, and returns what they typed **as a string**.
To use it as a number, convert it: `age = int(input("Age? "))`. Auto-checked exercises don't use
`input()`, because nobody is there to type.

## Summary

- `=` makes a name refer to a value; `x += 1` updates it.
- Clear `snake_case` names make code readable.
- Strings: `len`, `+`, `*`, `in`, indexing from 0, slices `s[a:b]` (b excluded), immutable.
- Methods like `.strip()`, `.lower()`, `.replace()`, `.split()` return new strings.
- f-strings: `f"{value:.2f}"` puts formatted values into text.

**Read next:** Think Python chapter 2, and the Python Tutorial's "Text" section.
