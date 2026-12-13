---
id: w02-02-dicts-sets-text
title: "Dictionaries, sets and working with text"
week: 2
order: 2
minutes: 45
objectives:
  - use dictionary methods and patterns (get, setdefault, items, sorting by value)
  - group values into a dictionary of lists
  - use sets for uniqueness and fast membership, and set operations
  - clean and count words in text, the first step of almost every NLP task
sources:
  - {id: think-python-3e, scope: "Chapter 10 Dictionaries (10.1-10.8) and Chapter 12 Text Analysis (12.1-12.5)"}
  - {id: python-tutorial-312, scope: "Section 5.4 Sets", page: 45}
  - {id: python-tutorial-312, scope: "Section 5.5 Dictionaries", page: 45}
verified: true
---
# Dictionaries, sets and working with text

Dictionaries and sets are built on the same idea, **hashing**, which makes looking something up
nearly instant, no matter how big the collection. That's why they're everywhere in data work:
counting words, grouping records, removing duplicates, checking "have I seen this before?".

## Dictionary patterns you'll use constantly

```python
stock = {"apple": 5, "pear": 0}

stock["kiwi"] = 12                 # add or replace
stock.get("mango", 0)              # 0: a default instead of a KeyError
del stock["pear"]                  # remove a key
list(stock)                        # ['apple', 'kiwi']: the keys, in insertion order
list(stock.values())               # [5, 12]
for fruit, n in stock.items():     # pairs
    print(fruit, n)
```

Dictionaries keep keys in the order you inserted them.

**Counting** (you saw it in week 1):

```python
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1
```

**Sorting by value** uses `sorted` with a key, just like last lesson:

```python
top = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
top[:3]   # the three most common (word, count) pairs
```

**Grouping**: a dictionary whose values are lists. Group words by their first letter:

```python
groups = {}
for w in ["apple", "avocado", "banana", "blueberry", "cherry"]:
    groups.setdefault(w[0], []).append(w)
# {'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry'], 'c': ['cherry']}
```

`setdefault(key, [])` returns the list for that key, creating an empty one first if the key is new.

**Inverting**: swap keys and values (only safe if the values are unique):

```python
code = {"red": 1, "green": 2}
by_number = {v: k for k, v in code.items()}   # a dict comprehension: {1: 'red', 2: 'green'}
```

Dictionary comprehensions look like list comprehensions with `key: value`.

## Sets

A **set** is an unordered collection of **unique** items:

```python
tags = {"python", "ml", "python"}     # {'python', 'ml'}: duplicates disappear
unique_words = set(words)             # remove duplicates from a list
"ml" in tags                          # very fast membership test
tags.add("nlp")
empty = set()                         # note: {} is an empty *dict*, not a set
```

Set operations answer questions about two groups at once:

```python
a = {"python", "sql", "git"}
b = {"python", "excel"}
a & b     # {'python'}               both   (intersection)
a | b     # all four skills          either (union)
a - b     # {'sql', 'git'}           in a but not in b (difference)
```

Checking `x in some_list` looks through the list item by item; `x in some_set` jumps straight to the
answer. For large collections that's the difference between seconds and microseconds.

## Working with text

Almost every NLP pipeline starts by turning raw text into **tokens**, small pieces it can count or look up.
Classic pipelines also clean the text first: they lowercase it and drop punctuation. (The tokenizers inside LLMs,
which you'll meet in week 7, usually keep both, because they carry meaning.) A simple version:

```python
import string

def tokenize(text):
    """Lowercase, strip punctuation from each word, drop empties."""
    words = []
    for raw in text.lower().split():
        word = raw.strip(string.punctuation)
        if word:
            words.append(word)
    return words

tokenize("Hello, world! Hello again.")   # ['hello', 'world', 'hello', 'again']
```

`string.punctuation` is a ready-made string of punctuation characters, and `strip` removes them
from both ends of a word, so apostrophes inside words like `don't` survive.

From tokens you can compute useful things:

- **Vocabulary size**: `len(set(tokens))`
- **Word frequencies**: a counting dictionary, then sort by value
- **Words in one text but not another**: set difference

You'll meet real tokenizers, which split words into sub-word pieces, in week 7. The ideas start here.

## Summary

- `d.get(k, default)`, `d.items()`, `del d[k]`; counting with `get(..., 0) + 1`; sort items by value with a key.
- Group into lists with `d.setdefault(k, []).append(x)`; dict comprehensions build or invert dictionaries.
- Sets hold unique items with fast `in`; `&`, `|`, `-` combine them. `set()` is empty, `{}` is a dict.
- Text processing: lowercase, split, strip punctuation, then count or compare with dicts and sets.

**Read next:** Think Python chapters 10 and 12 (12.1-12.5), and the Python Tutorial sections 5.4-5.5.
