---
id: w10-04-regression-class
title: "Wrapping the normal equation in a class: a fit/predict API and testing it"
week: 10
order: 4
minutes: 40
objectives:
  - design a small estimator class with fit, predict, coef_ and intercept_ in scikit-learn's style
  - spot the swapped-attribute bug in the course's class and fix it
  - test a hand-written model against scikit-learn on the same data
  - use name mangling and @property for what they are, not as security
sources:
  - {id: nu-ccmaclrl, scope: "4 - Multiple Linear Regression/implementation/using_normal_equation/normal_equation_defined_in_a_class.ipynb"}
verified: false
---
# Wrapping the normal equation in a class: a fit/predict API and testing it

A function that returns θ works, but every caller must remember to add the ones column, split θ into intercept and slopes, and add
the ones column again to predict. The course's notebook wraps all of that in a `LinearRegression` class with scikit-learn's method
names. This lesson builds the class, finds a real bug in the notebook's version, and shows how a test would have caught it.

## The scikit-learn estimator pattern

Every scikit-learn model follows the same contract:

- `fit(X, y)` learns from data and returns `self`, so calls can chain: `Model().fit(X, y).predict(X_new)`.
- Learned values end in an underscore: `coef_`, `intercept_`. The underscore signals "exists only after fit".
- `predict(X)` takes rows with the same columns as training and returns one prediction per row.

Matching that contract means your class can be swapped in wherever a scikit-learn regressor is used.

## A clean version

```python
import numpy as np

class NormalEquationRegression:
    def fit(self, X, y):
        X = np.asarray(X, float)
        Xb = np.c_[np.ones(len(X)), X]
        theta = np.linalg.lstsq(Xb, np.asarray(y, float), rcond=None)[0]
        self.intercept_ = theta[0]
        self.coef_ = theta[1:]
        return self

    def predict(self, X):
        return np.asarray(X, float) @ self.coef_ + self.intercept_
```

`predict` does not need the ones column at all: `Xθ` with a ones column equals `X·coef_ + intercept_`.

## The notebook's data

The notebook tests its class on six rows with three predictors:

```python
X = [[23, 3, 8], [15, 2, 7], [24, 4, 9], [29, 5, 4], [31, 7, 6], [25, 3, 10]]
y = [6562, 4569, 6897, 7562, 8234, 7485]
```

The least-squares solution is θ = (−63.43, 255.54, −57.19, 124.96): intercept first, then three slopes. The prediction for
the last row, [25, 3, 10], is about 7 403. The actual value is 7 485. scikit-learn's `LinearRegression` gives the same numbers.

## The bug in the notebook's class

The notebook stores θ in one private array and exposes it like this (paraphrased):

```python
@property
def coef_(self):
    return self.__thetas[0]          # this is the intercept

def intercept_(self):
    return self.__thetas[1:]         # these are the slopes
```

Two problems:

1. **The names are swapped.** θ[0] is the intercept, because the ones column comes first. So the notebook's `coef_` prints
   −63.43, and `intercept_` would return the three slopes. Its `predict` still works, because it uses the full θ internally.
   That is why the bug survived: the only output that looked checked was the prediction.
2. **`intercept_` is a plain method,** not a property. `lr.intercept_` therefore prints a bound-method object, not numbers. You
   would need `lr.intercept_()`, which breaks the scikit-learn convention.

The notebook also catches an exception just to raise it again (`except Exception as e: raise e`). That adds nothing; leave the
`try` out.

## Testing against a reference

A one-line comparison would have caught the swap:

```python
from sklearn.linear_model import LinearRegression as SkLR
mine, ref = NormalEquationRegression().fit(X, y), SkLR().fit(X, y)
assert np.isclose(mine.intercept_, ref.intercept_)
assert np.allclose(mine.coef_, ref.coef_)
assert np.allclose(mine.predict(X), ref.predict(X))
```

Test each public attribute, not just the end result. Here the predictions agreed while two of three attributes were wrong.

## About `__thetas` and `@property`

- A **double leading underscore** triggers *name mangling*: inside the class, `self.__thetas` is stored as
  `self._LinearRegression__thetas`. Its purpose is to avoid clashes with subclasses. It is not privacy; anyone can still read it.
- **`@property`** makes a method readable like an attribute, `lr.coef_` instead of `lr.coef_()`. It is useful when the value is
  computed, or when you want it read-only. For plain stored values, a normal attribute (as in the clean version) is simpler.

## Naming tip

The notebook calls its class `LinearRegression`, the same name as scikit-learn's. Import both in one file and one silently shadows
the other. Give your own class a distinct name, or import scikit-learn's under an alias as in the test above.
