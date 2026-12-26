---
id: w15-01-lines-general-form
title: "Lines in general form and the SVM decision rule"
week: 15
order: 1
minutes: 35
objectives:
  - convert a line from slope-intercept form to general form
  - explain why the general form can describe vertical lines and the slope-intercept form cannot
  - use the sign of ax + by + c to tell which side of a line a point is on
  - state the SVM decision rule sign(w·x + b) for the crocodile and alligator data
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/Support Vector Machine(new).pdf (crocodile and alligator example, decision boundary, margin, support vectors, hard vs soft margin)"}
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/Support Vector Machine - Math.pdf (equation of the line and the general form)"}
verified: false
---
# Lines in general form and the SVM decision rule

Week 14 met the SVM through scikit-learn and geometry. This week follows the course's two lecture decks, which build the same model
by hand. The "Introduction to SVM" deck tells the story with crocodiles and alligators. The "SVM – Math" deck then writes every line
as an equation. This lesson covers the first step: how to write a line so that it can act as a classifier.

## The crocodile and alligator data

The intro deck uses six animals, each described by two measurements (x₁ is size, x₂ is snout width):

| x₁ | x₂ | class |
|---:|---:|:--|
| 3 | 7 | alligator |
| 4 | 8 | alligator |
| 2 | 6 | alligator |
| 9 | 3 | crocodile |
| 9 | 2 | crocodile |
| 7 | 2 | crocodile |

The deck's plots show a different set of eight animals; lesson 2 uses it. On those plots the deck draws three lines that all separate
the classes. They separate these six animals too. Line 1 runs close to the alligators; a new alligator slightly below the
others falls on the crocodile side. Line 3 runs close to the crocodiles and has the mirror problem. Line 2 runs through the middle and
classifies both kinds of new points correctly. That is the whole idea of an SVM: **choose the separating line with the most room on
both sides**. The room is the **margin**; the training points that touch its edges are the **support vectors**.

## Slope-intercept form fails for vertical lines

School algebra writes a line as y = mx + b: slope m, intercept b. The math deck's first example has slope 0.5 and intercept 1:

  y = 0.5x + 1

This form has a gap. A vertical line, such as x = 4, has an infinite slope, so no value of m describes it. A vertical line is a
perfectly good classifier ("size below 4 → alligator"), so an SVM needs a form that includes it.

## The general form

Move every term to one side:

  0.5x − y + 1 = 0

Multiply by any non-zero constant and the line stays the same. Clearing the fraction (× 2) gives integer coefficients:

  x − 2y + 2 = 0

In general, a line is **ax + by + c = 0**. A vertical line is simply b = 0: x − 4 = 0. A horizontal line is a = 0. Nothing is
infinite any more.

## The sign tells the side

The general form gives more than an equation. Plug any point into the left-hand side, f(x, y) = x − 2y + 2:

| point | f | where it is |
|:--|--:|:--|
| (2, 2) | 0 | on the line |
| (2, 4) | −4 | above the line |
| (4, 1) | +4 | below the line |

Points on one side give positive values, points on the other side give negative values, and points on the line give zero. Which side
is positive depends on how you wrote the equation. Multiplying by −1 (−x + 2y − 2 = 0) describes the same line but flips every sign.
The deck writes its line so that points above give positive values. Both choices are correct; you only need to be consistent.

## From a line to a classifier

Rename the coefficients. With a weight vector **w** = (w₁, w₂) and a bias b, the line is

  w·x + b = w₁x₁ + w₂x₂ + b = 0

and the classifier is

  ŷ = +1 if w·x + b ≥ 0, else −1.

The deck labels one class +1 and the other −1. For the crocodile data, call alligators +1 and crocodiles −1. Any line that puts all
three alligators on the positive side and all three crocodiles on the negative side has zero training error. Lines 1, 2 and 3 all do.
The next lesson finds the one line the SVM picks, by turning "most room on both sides" into an equation.

```python
import numpy as np

X = np.array([[3, 7], [4, 8], [2, 6], [9, 3], [9, 2], [7, 2]])
y = np.array([1, 1, 1, -1, -1, -1])          # alligator = +1


def predict(w, b, X):
    return np.where(X @ w + b >= 0, 1, -1)

# the line x2 = x1 (w = (-1, 1), b = 0) separates the training data
print(predict(np.array([-1, 1]), 0, X))       # [ 1  1  1 -1 -1 -1]
```

## Hard margin and soft margin

The intro deck ends with the two kinds of SVM. A **hard-margin** SVM demands that every training point sits on the correct side,
outside the margin. It works only for linearly separable data. One mislabelled or unusual point can become a support vector and drag
the boundary towards it. A **soft-margin** SVM allows some points inside the margin, or even on the wrong side, for a price. Lesson 3
writes that price down: the hinge loss.

The deck also calls the hard margin "linear SVM" and the soft margin "non-linear SVM". Do not copy that. Both draw a straight boundary
here. Only a kernel makes the boundary curved (week 14 lesson 4).

## Common mistakes

- Reading "positive means above" as a rule. It depends on the sign convention of your equation.
- Thinking a line with zero training error is good enough. Lines 1 and 3 have zero training error and still misclassify reasonable
  new points.
- Forgetting that ax + by + c = 0 and 2ax + 2by + 2c = 0 are the same line. This scaling freedom matters in the next lesson.
