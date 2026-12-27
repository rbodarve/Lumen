---
id: w34-04-data-and-information
title: "Data and information: when does a number become useful?"
week: 34
order: 4
minutes: 30
objectives:
  - define data and information and give an example of processing that turns one into the other
  - tell structured from unstructured data
  - check that every piece of "information" follows from the data it claims to come from
  - compute simple information (averages, shares, monthly totals) from raw records
sources:
  - {id: nu-ctinfmgl, scope: "01 - Data versus Information/CTINFMGL_Lecture01.pdf (1.1 data vs information: definitions, weather example, examples of data and information; goal of a DBMS: data to information to knowledge); Data versus Information.pdf (structured and unstructured data, definition and decision-making slides, daily expenses example and charts)"}
verified: false
---
# Data and information: when does a number become useful?

Information Management starts the third subject of this block. Its first lecture separates two words that everyday speech mixes up. The distinction is simple, but it matters for everything that follows: a database stores data, and its value is the information people can get out of it.

## Two definitions

**Data** are raw facts: numbers, text, images, sounds, readings. On their own they support no decision. A list of temperature readings for one day is data.

**Information** is data that has been processed (organised, summarised, analysed) and put in a context, so that it is useful for a decision. The day's average temperature, the summary "warm and dry", and a rain forecast are information.

The course manual adds a chain: a DBMS helps turn data into information, information into knowledge, and knowledge into action (the manual's third step reads "Knowledge of the action", which presumably means this). The manual's weather example covers the first step; extended to the whole chain, it reads: readings (data), averages and trends (information), "this month is drier than usual" (knowledge), "water the garden" (action).

The same item can be either, depending on use. A receipt is information to the shopper, who reads the total, and data to the shop's analyst, who adds up a million receipts.

## Structured and unstructured

The slide deck adds a second distinction:

- **structured data** fits fixed fields: spreadsheets, transaction tables;
- **unstructured data** has no fixed fields: emails and posts, audio, video, images, web pages, many sensor streams.

Relational databases (lesson 05) are built for structured data. Much of the world's data is unstructured, which is one reason document stores and other NoSQL systems exist. The line is not sharp. An email has structured headers (sender, date) and an unstructured body.

## Information must follow from the data

The deck's own example is daily expenses on food and transport "for the year 2024". Its table shows three sample rows, 19 to 21 November, with food at 15, 20 and 18 pesos, and "…" for the rest. Next to it are "information" statements: on average you spend 100 pesos on food; 40% of your allowance goes to food; you can save 50 pesos by walking. A chart then shows monthly spending for January to April.

As a lesson about the idea, this works. As information derived from the data shown, it does not hold up:

- daily food values of 15 to 20 pesos cannot average 100 pesos a day (the three rows shown average about 17.7). The figure of 100 needs a longer period, perhaps a week, that the statement never names;
- the allowance is not in the table, so "40% of your allowance" cannot be computed from it;
- the chart's months (January to April) come from rows the slide does not show, so a reader cannot check them against the table.

This is the test to apply to any report: can each statement be computed from the data it cites, with the period and the units stated? "Average daily food spending, 19 to 21 November 2024: 17.7 pesos" passes. "On average you spend 100 pesos on food" does not, until it says per what.

## From records to information

```python
from collections import defaultdict

rows = [("2024-11-19", 15, 10), ("2024-11-20", 20, 12), ("2024-11-21", 18, 8)]

food = [f for _, f, _ in rows]
transport = [t for _, _, t in rows]
print(round(sum(food) / len(food), 1))                     # 17.7 per day
print(round(sum(food) / (sum(food) + sum(transport)), 2))  # 0.64 of spending

monthly = defaultdict(int)
for day, f, t in rows:
    monthly[day[:7]] += f + t
print(dict(monthly))                                       # {'2024-11': 83}
```

Each printed number is information, because it answers a question with a stated period. The share 0.64 is of total spending on food and transport, not of the allowance. That difference is exactly what the slide's 40% statement leaves unclear.
