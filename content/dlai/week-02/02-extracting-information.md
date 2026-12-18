---
id: w02-02-extracting-information
title: "Extracting information from text with a model"
week: 2
order: 2
minutes: 45
objectives:
  - write a prompt that asks for specific facts in a fixed, parseable format
  - parse a model's list or key-value answer into Python data
  - check extracted facts against the source text, and handle answers that break the format
  - decide when plain Python is enough and a model is not needed
sources:
  - {id: dlai-ai-python-beginners, scope: "Module 3: Reading journals from food critics; Extracting restaurant information from journal entries"}
  - {id: python-tutorial-312, scope: "Section 7.2.2 Saving structured data with json", page: 65}
  - {id: python-tutorial-312, scope: "Section 8.3 Handling Exceptions", page: 68}
verified: false
---
# Extracting information from text with a model

The course's food-critic example reads journal entries and asks a model to pull out the restaurant names and the best dishes.
This is **extraction**: turning free text into data a program can use. The model does the reading; your code has to make the answer
usable and check it.

## Ask for a format you can parse

A model answers in whatever shape seems natural unless you say otherwise. Compare:

```python
prompt = f"What restaurants are in this entry? {entry}"
# Answer: "The critic visited two places: Lola's Kitchen, which ... and also Hoshi Ramen."
```

with a prompt that fixes the format:

```python
prompt = f"""From the journal entry below, list every restaurant name.
Write one name per line, with no numbering and no other text.
If there are none, write NONE.

Entry:
{entry}"""
# Answer: "Lola's Kitchen\nHoshi Ramen"
```

The second answer splits straight into a list. A good extraction prompt says **what** to extract, the **exact output format**,
**what to do when nothing is found**, and keeps the input clearly separated, here under "Entry:". The course shows the same idea
with a table and with a dictionary-like layout.

## Parse defensively

Even with a clear format, models drift: a bullet here, a numbered line there, a polite "Here are the restaurants:" first. Parse with
that in mind:

```python
def parse_names(answer):
    names = []
    for line in answer.splitlines():
        line = line.strip().lstrip("-*•").strip()
        if line and line.upper() != "NONE":
            names.append(line)
    return names
```

For key-value answers such as `Dish: sisig`, split each line once on the first colon: `key, value = line.split(":", 1)`. The `1`
keeps colons inside the value ("Time: 7:30") intact.

When structure matters more, ask for **JSON** and read it with `json.loads(answer)`. Wrap that call in `try`/`except
json.JSONDecodeError`, because one stray sentence before the `{` breaks it. The AI/ML curriculum's week 9 covers structured
outputs, which make the model's answer follow a schema.

## Check the facts against the source

A model can **invent** an answer that fits the format perfectly. Asked for restaurants in an entry that names none, it may return a
plausible name rather than NONE. For extraction you have a strong check: a real name should appear in the text you gave it.

```python
text = entry.lower()
grounded = [n for n in names if n.lower() in text]
```

This catches made-up names and spelling changes. It is a simple test (a name split over a line break, or written differently, would
fail it), so treat a mismatch as "look at this one", not as proof the model was wrong.

## When you do not need a model

If the information has a fixed shape, plain Python is faster, free, offline and exact: a date in `YYYY-MM-DD` form, a price after
"PHP", the lines that start with "Dish:". Use a model when the text is free-form and the facts could be written many ways. The
course's journals are a good case: critics mention restaurants in any sentence, in any order.

Even then, many projects mix the two: the model extracts, and code cleans, checks and counts.

> **Takeaway:** ask for an exact, parseable format with a rule for "nothing found". Parse defensively, check every extracted fact
> against the source text, and use plain Python when the data has a fixed shape.
