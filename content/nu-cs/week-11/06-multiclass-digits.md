---
id: w11-06-multiclass-digits
title: "More than two classes: one-vs-rest, softmax, and handwritten digits"
week: 11
order: 6
minutes: 45
objectives:
  - extend logistic regression to many classes with one-vs-rest and with softmax
  - compute softmax stably and read predict_proba for ten classes
  - explain why a 96% accurate "is it an 8?" model can still miss a third of the eights
  - train and evaluate a digit classifier with scikit-learn's four-step pattern
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/digits_dataset/logistic_regression_digits_dataset.ipynb (gradient ascent, one-vs-all, models for 0, 2 and 8)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/digits_dataset/LogisticRegression_toy_digits.ipynb (four-step modelling pattern, accuracy)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/mnist_dataset/LogisticRegression_MNIST.ipynb"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/iris_dataset/LogisticRegression.ipynb (softmax shapes)"}
verified: false
---
# More than two classes: one-vs-rest, softmax, and handwritten digits

Everything so far had two classes. The course's digit notebooks classify images of handwritten digits 0-9: ten classes. scikit-learn
ships the dataset: 1 797 images of 8 × 8 pixels, each pixel an integer from 0 to 16, flattened to 64 features. The classes are
balanced, with 174 to 183 images each.

One naming note: the notebook titled "MNIST" also calls `load_digits()`. Real MNIST has 70 000 images of 28 × 28 pixels and must be
downloaded. Both notebooks use the same small offline dataset.

## Strategy 1: one-vs-rest

The first digits notebook trains a separate binary model per digit: "is it a 0?", "is it a 2?", "is it an 8?". Do this for all ten
digits and predict the digit whose model gives the highest probability. That is **one-vs-rest** (OvR, also "one-vs-all").

With a fixed train/test split (80/20, pixels divided by 16 as in the notebook), ten hand-built binary models predict the right digit
for 95.6% of test images.

OvR is simple and works with any binary classifier. Its weakness: the ten models are trained separately, so their probabilities
are not coordinated. On the test images, the ten "yes" probabilities for one image summed to anything from 0.19 to 1.55.

## The accuracy trap in the binary models

The notebook reports the accuracy of each binary model. Look at the 8-detector on the same split:

| Model | Test accuracy | Recall for "8" |
|---|---|---|
| Always answer "not 8" | 89.2% | 0.0 |
| Logistic regression, 8 vs rest | 96.4% | 0.667 |

Only 10.8% of test images are eights, so doing nothing already scores 89%. The model's 96% hides that it misses a third of the
eights. This is week 6's imbalance lesson: for a one-vs-rest component, report recall and precision, not just accuracy. The
0-detector looks better (99.7% accuracy, recall 1.0) because zeros are visually distinctive.

## Strategy 2: softmax (multinomial) regression

The Iris notebook sketches the alternative in its comments: one weight **matrix** instead of one weight vector.

```
x: [N, D]     W: [D, C]     logits = x @ W: [N, C]
softmax(z)ⱼ = e^(zⱼ) / Σₖ e^(zₖ)
```

Each class gets a score. Softmax turns the C scores into probabilities that are positive and **sum to 1**. With two classes it
reduces to the sigmoid. The loss is the multi-class cross-entropy, `−ln p(true class)`, and it is trained jointly, so the classes
compete.

The notebook subtracts the row maximum from the logits before exponentiating. That is not optional:

```python
z = np.array([1000.0, 1001, 1002])
np.exp(z) / np.exp(z).sum()          # [nan, nan, nan]: e^1000 overflows
e = np.exp(z - z.max()); e / e.sum() # [0.090, 0.245, 0.665]
```

Subtracting a constant from every score leaves softmax unchanged, because it cancels in the fraction. It keeps every exponent at or
below 0.

The notebook's comment writes `np.max(logits, axis=1)`. For a [N, C] array that gives shape [N], which does not broadcast row by row.
Add `keepdims=True` to get [N, 1].

scikit-learn's `LogisticRegression` uses softmax automatically when y has more than two classes (with the default lbfgs solver). On the
same 80/20 split it scores **96.4%**, slightly above hand-built OvR. Its `coef_` has shape (10, 64): one row of 64 pixel weights per
digit. For Iris it is (3, 4), and the three-class model fits the training flowers at 97.3%, solving lesson 4's versicolor problem.

## The four-step pattern

The toy-digits notebook teaches scikit-learn's standard pattern:

```python
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

digits = load_digits()
x_tr, x_te, y_tr, y_te = train_test_split(digits.data, digits.target, test_size=0.25, random_state=0)
model = LogisticRegression()          # 1. create
model.fit(x_tr, y_tr)                 # 2. fit
model.predict(x_te[:1])               # 3. predict
model.score(x_te, y_te)               # 4. evaluate: 0.951
```

With the notebook's exact settings, this prints a `ConvergenceWarning`: lbfgs stopped at its 100-iteration limit on raw 0-16 pixels.
Add `StandardScaler` in a pipeline with `max_iter=1000`, and accuracy rises to **96.7%** with no warning.

## Which digits get confused?

The confusion matrix of the notebook-settings model shows its largest errors: three 8s predicted as 1, three 2s predicted as 3, two 5s
predicted as 9, and two 1s predicted as 8. These are pairs that share strokes at 8 × 8 resolution. A linear model weighs each pixel
independently, which limits how well it can separate them. The convolutional networks later in the curriculum learn local stroke
patterns instead.

With ten balanced classes, guessing the most common class gives only 11.6% on this test set. That makes 95-97% a strong result for
a linear model.
