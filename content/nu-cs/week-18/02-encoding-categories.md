---
id: w18-02-encoding-categories
title: "Encoding categories: one-hot, ordinal, label and target encoding"
week: 18
order: 2
minutes: 40
objectives:
  - one-hot encode a categorical column and keep train and test columns aligned
  - say when an ordinal code is meaningful and when it invents an order
  - explain what LabelEncoder is for
  - show how naive target encoding leaks the label and how cross-fitting prevents it
sources:
  - {id: nu-ccmaclrl, scope: "10 - Additional Topics (Bias and Variance, Feature Engineering, Cross Validation)/Feature Engineering/Feature_Engineering.ipynb (encoding of categorical variables: one-hot, label and target encoding)"}
verified: false
---
# Encoding categories: one-hot, ordinal, label and target encoding

Most models need numbers. The notebook lists three ways to turn a category into numbers. Each one tells the model something different
about the categories, and only one of those messages is always true.

## One-hot encoding

One-hot encoding makes one 0/1 column per category:

| color | color_blue | color_green | color_red |
|:--|--:|--:|--:|
| red | 0 | 0 | 1 |
| blue | 1 | 0 | 0 |
| green | 0 | 1 | 0 |

It claims nothing about order or distance: every pair of colours is equally different. That makes it the safe default for nominal
categories (brand, colour, port of embarkation). The cost is width. A column with 300 brands becomes 300 columns, mostly zeros.

Two tools do it:

- `pd.get_dummies(df, columns=[...])` is quick, but it builds columns from whatever categories appear in *that* frame. Encode train
  and test separately and a category missing from one gives the two frames different columns (lesson 6 shows the crash).
- `OneHotEncoder(handle_unknown="ignore")` learns the categories from the training rows and gives any new frame the same columns.
  An unseen category becomes all zeros instead of an error. Inside a `ColumnTransformer`, it is the reliable choice.

For linear models, the dummy-variable trap (week 8) still applies: with an intercept, drop one column (`drop="first"`) if you need
interpretable coefficients.

## Ordinal and label codes

An ordinal code maps each category to an integer: 0, 1, 2 ... It is compact, but a model reads integers as amounts. That is right for
categories with a real order:

```python
size_order = {"small": 0, "medium": 1, "large": 2}
```

It is wrong for categories without one. The notebook encodes phone damage as cracked screen = 0, dent = 1, water = 2. A linear model now
assumes "dent" sits exactly halfway between the other two and that water damage is twice a dent. Nothing in the data says that. A tree
can partly undo a bad order with extra splits, but it wastes depth doing it.

The notebook also applies `LabelEncoder` to the colour column. In scikit-learn, `LabelEncoder` is meant for the **target** `y`
(class labels), and it orders categories alphabetically. For ordered features use `OrdinalEncoder(categories=[...])` with the order you
choose. For unordered features use one-hot.

## Target encoding, and how it leaks

Target encoding replaces each category with the mean target of its rows: brand → average price of that brand. It turns 300 brands into
one informative column. The danger is that each row's own label is part of the mean that encodes it.

A test with pure noise shows the leak. Take 1 000 rows, a category with 300 random levels and a random 0/1 label. Nothing can be
learned. Encode with plain category means computed on the training rows and fit a logistic regression:

| encoding | train accuracy | test accuracy |
|:--|--:|--:|
| naive category means | **0.743** | 0.537 |
| `TargetEncoder` (cross-fitted) | 0.511 | 0.493 |

The naive encoding "finds" 74% accuracy in pure noise. Most levels have only two or three rows, so the mean of a level is mostly its own
rows' labels. The test score shows that nothing real was learned.

scikit-learn's `TargetEncoder` (version 1.3 and later) prevents this with **cross-fitting**. During `fit_transform`, it splits the
training rows into folds and encodes each fold with means computed on the other folds, so no row sees its own label. It also shrinks
the means of rare levels towards the overall mean. Its honest training score of about 0.5 matches the truth.

## Choosing

| category kind | encoding |
|:--|:--|
| no order, few levels | one-hot (`OneHotEncoder`) |
| real order | `OrdinalEncoder` with an explicit order |
| no order, many levels | `TargetEncoder` (cross-fitted), or group rare levels into "other" and one-hot |
| the target itself | `LabelEncoder` |

## Common mistakes

- Encoding train and test separately with `get_dummies`.
- Giving unordered categories integer codes for a linear or distance-based model.
- Using `LabelEncoder` on features.
- Computing target means on the same rows they encode.
