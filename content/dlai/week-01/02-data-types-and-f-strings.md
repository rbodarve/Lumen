---
id: w01-02-data-types-and-f-strings
title: "Data in Python: text, numbers and f-strings"
week: 1
order: 2
minutes: 40
objectives:
  - tell strings, integers and floats apart, and check a type with type()
  - calculate with +, -, *, /, //, % and **
  - explain why 0.1 + 0.2 is not exactly 0.3
  - combine text and calculations in an f-string, with a set number of decimals
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 1: Data in Python; Combining text and calculations"}
  - {id: think-python-3e, scope: "1.1 Arithmetic operators; 1.4 Strings; 1.5 Values and types; 5.1 Integer division and modulus"}
  - {id: python-tutorial-312, scope: "Section 7.1.1 Formatted String Literals", page: 60}
  - {id: python-tutorial-312, scope: "Chapter 15 Floating-Point Arithmetic: Issues and Limitations", page: 113}
verified: false
---
# Data in Python: text, numbers and f-strings

Everything a program works with is **data**: a name, a price, a chatbot's answer. Python sorts data into **types**, and the type
decides what you can do with it. This lesson covers the three types you use every day and the f-string, which joins text and numbers
into one readable line.

## Three everyday types

| type | name in Python | examples |
|---|---|---|
| text | `str` (string) | `"Manila"`, `'42'`, `""` (the empty string) |
| whole number | `int` (integer) | `7`, `-3`, `2026` |
| decimal number | `float` | `3.5`, `0.1`, `-2.0` |

Single and double quotes both make a string. Pick one and stay with it. Use the other kind when the text contains a quote:
`"It's done"`.

`type()` tells you the type of a value:

```python
print(type("42"))   # <class 'str'>
print(type(42))     # <class 'int'>
print(type(42.0))   # <class 'float'>
```

`"42"` and `42` look alike on screen but behave differently. `"42" + "1"` gives `"421"` (strings are **joined**), while `42 + 1`
gives `43`. Mixing them, `"42" + 1`, raises a `TypeError`. Convert on purpose with `int("42")`, `float("3.5")` or `str(42)`.

## Calculating

| operator | meaning | example | result |
|---|---|---|---|
| `+ - *` | add, subtract, multiply | `3 * 4` | `12` |
| `/` | divide (always a float) | `7 / 2` | `3.5` |
| `//` | divide, round down | `7 // 2` | `3` |
| `%` | remainder | `7 % 2` | `1` |
| `**` | power | `2 ** 10` | `1024` |

`/` returns a float even when the answer is whole: `6 / 3` is `2.0`. `//` and `%` work as a pair: 125 minutes is `125 // 60` = 2
hours and `125 % 60` = 5 minutes. Python follows the usual order: powers, then `* / // %`, then `+ -`. Use brackets when in doubt.

## Floats are close, not exact

```python
print(0.1 + 0.2)          # 0.30000000000000004
print(0.1 + 0.2 == 0.3)   # False
```

A computer stores floats in binary, and 0.1 has no exact binary form, just as 1/3 has no exact decimal form. The error is tiny, but
it is there. Two rules follow:

- Round when you **show** a float (see f-strings below).
- Do not test floats with `==`. Check that they are close: `abs(a - b) < 1e-9`, or `math.isclose(a, b)`.

## f-strings: text and calculations together

Put an `f` before the opening quote, and anything in `{ }` is calculated and inserted:

```python
city = "Cebu"
nights = 3
price = 2450.5
print(f"{nights} nights in {city} cost {nights * price} pesos")
# 3 nights in Cebu cost 7351.5 pesos
```

(The lines with `=` create **variables**, the subject of the next lesson.)

Add a **format** after a colon inside the braces:

| format | meaning | `{7351.5:...}` gives |
|---|---|---|
| `.2f` | two decimals | `7351.50` |
| `,.2f` | thousands separator, two decimals | `7,351.50` |
| `.0f` | no decimals (rounded) | `7352` |

and `{0.25:.0%}` gives `25%`. Formatting changes only how the number is **shown**: the value itself is not rounded.

Without the `f`, the braces are printed as they are: `"{city}"` shows `{city}`. This is the most common f-string bug, and it is
silent: no error, just a wrong text.

## Why this matters for AI

A prompt to a language model is a string. In the course you build prompts by putting data into text with f-strings, and the model's
reply comes back as a string too, even when it contains a number. `"42"` from a model must become `int("42")` before you can add to
it.

> **Takeaway:** strings, ints and floats behave differently, so convert on purpose. Floats are approximate: round when you show
> them and compare with a tolerance. An f-string, with its `f`, puts calculated values into text.
