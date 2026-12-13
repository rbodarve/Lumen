---
id: w05-06-features-pipelines-testing
title: "Features, pipelines and testing ML code"
week: 5
order: 6
minutes: 55
objectives:
  - turn numeric, categorical, missing and text data into model-ready features
  - combine per-column preprocessing with ColumnTransformer inside one Pipeline
  - represent text with bag-of-words and TF-IDF, the ancestors of embeddings
  - write pre-train tests, post-train behavioural tests and evaluation tests with pytest
  - see how the same test types apply to LLM applications
sources:
  - {id: python-data-science-handbook, scope: "Notebook 5.04: Feature Engineering (categorical features, text features, derived features, imputation, feature pipelines)"}
  - {id: eyan-testing-ml, scope: "Whole post: pre-train tests, post-train tests (invariance, directional expectations), evaluation tests"}
verified: true
---
# Features, pipelines and testing ML code

Real data isn't a clean NumPy array of numbers. It has categories, missing values and free text, and the
code that transforms it is where most ML bugs live. This lesson covers the standard transformations and how
to test ML code, finishing the classic-ML toolkit you'll lean on when building and evaluating LLM systems.

## Turning data into features

Models need numbers. The standard recipes:

| Data | Problem | Transformer |
|---|---|---|
| numeric | different scales | `StandardScaler` (lesson 2) |
| numeric with gaps | `NaN` crashes most models | `SimpleImputer(strategy="median")` (fill with the training median) |
| categorical (`"red"`, `"blue"`) | not numbers, and no order | `OneHotEncoder`: one 0/1 column per category |
| text | variable length, no numbers | `CountVectorizer` / `TfidfVectorizer` |

**Why one-hot, not 1, 2, 3?** Encoding red=1, green=2, blue=3 invents an order and distances (is blue "3× red"?)
that a linear model will take literally. One-hot gives each category its own column and weight.
`OneHotEncoder(handle_unknown="ignore")` makes a category never seen in training encode as all zeros instead
of raising an error, which you want in production.

**Derived features** often matter more than the model: the hour or weekday from a timestamp, a ratio of two
columns, a text's length, whether an email address is from a free provider. They come from understanding
the problem, the lesson 1 advice again.

## ColumnTransformer: different columns, different steps

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numeric = ["age", "monthly_spend"]
categorical = ["plan", "country"]

preprocess = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeric),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
])
model = make_pipeline(preprocess, LogisticRegression(max_iter=1000))
model.fit(df_train, y_train)            # a DataFrame goes in; columns are selected by name
```

Everything (medians, means, SDs, the category list) is learned inside `fit` from training data only, so
cross-validating `model` is leakage-free (lesson 3). The whole object can be saved with `joblib.dump(model, "model.joblib")`
and loaded in production, where the same preprocessing then runs automatically.

## Text features: bag-of-words and TF-IDF

**Bag-of-words** (`CountVectorizer`) builds a vocabulary from the training texts and represents each text as a
vector of word counts: one column per vocabulary word, most of them 0 (a *sparse* matrix). Word order is lost.

**TF-IDF** (`TfidfVectorizer`) rescales the counts: a word's weight rises with how often it appears in *this*
text (term frequency) and falls with how many texts contain it (inverse document frequency). So one "the"
counts for less than one "refund". Each row is then normalised to unit length, so the dot product of two
rows is their **cosine similarity** (week 3).

```python
from sklearn.feature_extraction.text import TfidfVectorizer
text_model = make_pipeline(TfidfVectorizer(), LogisticRegression())
text_model.fit(train_texts, train_labels)
text_model.predict(["the app crashes on login"])
```

One detail to know: in the textbook formula, a word that appears in every text gets weight 0. scikit-learn's version never
lets the IDF factor fall below 1, so a "the" repeated many times in a text can still get a large weight. `stop_words="english"` removes such
words, and `sublinear_tf=True` softens the effect of repeats.

TF-IDF + logistic regression is a strong, fast, cheap text-classification baseline, and TF-IDF-style
keyword search (BM25) is still used next to embeddings in RAG systems (week 9). Embeddings (week 9) fix its
main weakness: "car" and "automobile" share no words, so bag-of-words sees no similarity between them at all.

## Testing ML code

ML code can be wrong without crashing: a shuffled label column or a leaky feature just gives a worse (or
suspiciously better) number. Use pytest (week 2) at three levels.

**1. Pre-train tests: is the implementation correct?** Run fast, without a trained model.

- Unit tests for feature functions, with small hand-computed cases.
- Output shapes and value ranges: a preprocessor returns the right number of columns and no `NaN`s; probabilities lie in $[0, 1]$.
- Training on a single tiny batch can reach near-zero loss. If the model can't even memorise 10 examples, something's broken.
- Loss decreases after one step of training.

**2. Post-train behavioural tests: did it learn sensible behaviour?**

- **Invariance:** changing something irrelevant shouldn't change the prediction (a customer's name, the ticket ID).
- **Directional expectation:** changing a feature one way should move the prediction the expected way
  (more failed payments should not *lower* churn risk).
- **Minimum functionality:** a handful of obvious cases must be right ("my card was charged twice" is a billing ticket).

**3. Evaluation tests: is it good enough?** Assert that the metric on a fixed held-out set beats the baseline
and a minimum threshold, and that it doesn't get worse on important subgroups. Run these before shipping
any new model.

```python
def test_name_does_not_change_prediction(model, customer):
    other = {**customer, "name": "Someone Else"}
    assert model.predict_proba(to_frame(customer))[0, 1] == model.predict_proba(to_frame(other))[0, 1]
```

These carry straight over to LLM applications: invariance ("adding 'urgent!!' shouldn't change the
routed department"), directional ("adding 'our whole site is down' shouldn't lower the ticket's priority"), minimum
functionality (a golden set of must-pass prompts), and evaluation thresholds in CI. You'll build exactly
that in week 11.

## Summary

- Scale numbers, impute gaps, one-hot categories (`handle_unknown="ignore"`), vectorise text; derived features often matter most.
- `ColumnTransformer` applies per-column preprocessing; inside a Pipeline it's leakage-free and saves as one object.
- Bag-of-words counts words; TF-IDF down-weights common ones. TF-IDF + logistic regression is a strong text baseline, but it misses synonyms.
- Test ML code at three levels: pre-train (implementation), post-train behaviour (invariance, direction, minimum functionality), and evaluation thresholds.

**Read next:** PDSH notebook 5.04 (Feature Engineering); Eugene Yan's "How to Test Machine Learning Code and Systems".
