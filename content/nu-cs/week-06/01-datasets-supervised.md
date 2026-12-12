---
id: w06-01-datasets-supervised
title: "Datasets for supervised learning: feature types, encoding and tasks"
week: 6
order: 1
minutes: 40
objectives:
  - identify the features, label, examples and feature types (numeric, nominal, ordinal, binary) of a dataset
  - tell binary classification, multiclass classification and regression apart
  - encode categorical features with ordinal codes or one-hot columns, and choose the right one
  - list the common supervised algorithms this subject covers
sources:
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/Supervised Learning.pdf (types of ML, data and dataset, what is supervised learning, tasks, algorithms)"}
verified: false
---
# Datasets for supervised learning: feature types, encoding and tasks

Supervised learning trains a model on **labelled** examples, so that it can predict the label of new ones. Before choosing an
algorithm you must understand the table you have: what each column means, which column is the answer, and what *kind* of values
each column holds.

## Anatomy of a dataset

```
            features (X)                                         label (y)
        ┌───────────────────────────────────────────────────┐  ┌───────────┐
  row 0 │ sepal_len  sepal_wid  petal_len  petal_wid        │  │ setosa    │   ← one example
  row 1 │   5.7        2.8        4.1        1.3            │  │ versicolor│
  ...   └───────────────────────────────────────────────────┘  └───────────┘
```

**Data** is any recorded information: numbers, text, images. A **dataset** is a collection of examples, usually one per row.
The label column is also called the **class** or **target**. Some columns are neither: an `Id` column identifies a row but
carries no information about the label, so the course notebook drops it before training.

## Feature types

| Type | Values | Order? | Example |
|---|---|---|---|
| **numeric** (continuous or count) | numbers where differences mean something | yes | height in cm, number of rooms |
| **nominal** (categorical) | names of categories | no | eye colour, city |
| **ordinal** | categories with a natural order | yes, but gaps are unknown | shirt size S < M < L, education level |
| **binary** | two values | — | has_scales, is_member |

Models compute with numbers, so every non-numeric feature must be **encoded**.

## Encoding categorical features

**Ordinal encoding** replaces each category with an integer: `S → 0, M → 1, L → 2` (lesson w05-03 did this with `map`). It is
right for **ordinal** features, because the order is real.

For a **nominal** feature it is wrong. `Manila → 0, Cebu → 1, Davao → 2` tells a distance-based model that Davao is twice as far
from Manila as Cebu is, which means nothing. Use **one-hot encoding** instead: one 0/1 column per category.

```python
import pandas as pd
df = pd.DataFrame({"city": ["Manila", "Cebu", "Davao", "Cebu"], "size": ["S", "L", "M", "S"]})
pd.get_dummies(df, columns=["city"], dtype=int)
#    size  city_Cebu  city_Davao  city_Manila
# 0     S          0           0            1
# 1     L          1           0            0
# ...
```

Every pair of cities is now the same distance apart. The cost is one column per category. A feature with 10 000 distinct values
(such as a user ID) would add 10 000 columns. Such features need other treatment, or should be dropped.

In scikit-learn the same encoders are `OneHotEncoder` and `OrdinalEncoder`. Their advantage: they remember the categories seen
during `fit`, so the test set gets exactly the same columns.

## Supervised tasks

| Task | Label | Example |
|---|---|---|
| **binary classification** | one of two classes | spam / not spam, malware / benign |
| **multiclass classification** | one of three or more classes | iris species, handwritten digit 0-9 |
| **regression** | a continuous number | house price, tomorrow's temperature |

The *label type* decides the task, not the feature types. A model that predicts a 1-5 star rating can be framed as either: as
multiclass (5 classes) or as regression (a number from 1 to 5). The choice changes which errors count as worse. Under
regression, predicting 4 for a true 5 is a smaller error than predicting 1. Under classification, both are simply wrong.

## The algorithms ahead

This subject builds up these supervised algorithms, one or two weeks each: **k-nearest neighbours** (done), **linear regression**,
**logistic regression**, **support vector machines** and **decision trees**. Each makes a different assumption about how features
relate to the label. The evaluation tools of this week work for all of them.

## Summary

- A dataset has examples (rows), features (X) and one label column (y). Drop identifiers such as `Id`.
- Feature types: numeric, nominal, ordinal, binary. All must become numbers.
- Ordinal encoding for ordered categories; one-hot encoding (`pd.get_dummies`, `OneHotEncoder`) for unordered ones.
- Binary or multiclass classification predicts a category; regression predicts a number. The label decides the task.
