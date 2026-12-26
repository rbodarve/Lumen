---
id: w14-01-text-preprocessing-pipeline
title: "The text pre-processing pipeline: the slides' seven steps, in order, with their trade-offs"
week: 14
order: 1
minutes: 35
objectives:
  - list the slides' seven pre-processing steps and explain what each removes or merges
  - write a small pre-processing function and apply it before vectorising
  - spot when a "cleaning" step deletes useful signal
  - read a document-term matrix built from cleaned text
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/NLP Text pre-processing techniques.pdf (what NLP is, steps in text pre-processing, count vectorizer and TF-IDF examples)"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/Naive Bayes Classifier (old).pdf (Bayes theorem, shopping prediction example)"}
verified: false
---
# The text pre-processing pipeline: the slides' seven steps, in order, with their trade-offs

Week 13 used text pre-processing piece by piece. The course's NLP slides put the pieces in one order, and this lesson follows them.
It closes the Naive Bayes unit before the course turns to support vector machines.

## What NLP is

The slides define natural language processing as analysing text and speech data. Tasks range from simple recognition (which words
appear) through sentiment analysis (is a review positive?) to text generation. Their examples include machine translation and voice
assistants. Every one of these first needs text turned into something a model can use. That is pre-processing.

## The seven steps

| Step | What it does | Slides' example |
|---|---|---|
| 1. Lowercasing | Makes "Free" and "free" the same token | "Free" → "free" |
| 2. Tokenisation | Splits text into units (usually words) | "I see a cute dog" → I, see, a, cute, dog |
| 3. Removing punctuation, special characters, URLs, digits | Drops tokens judged to be noise | "I have $5.00 in my account" → "I have in my account" |
| 4. Stop-word removal | Drops very common words | "I see a cute dog" → "see cute dog" |
| 5. Stemming | Chops suffixes by rule | connecting, connects → connect; changing → chang |
| 6. Lemmatisation | Maps to the dictionary form | changing, changed → change |
| 7. Count or TF-IDF vectorising | Builds the numeric matrix | (below) |

Usually you choose **one of** steps 5 and 6, not both. The slides' own example shows why stemming is crude: "changing" becomes the
non-word "chang".

## The slides' worked example

Three documents: "The cat sat", "The cat sat in the hat" and "The cat with the hat". After stop-word removal and lemmatisation,
they become "cat sat", "cat sat hat" and "cat hat". Counting gives:

| Document | cat | hat | sat |
|---|---|---|---|
| cat sat | 1 | 0 | 1 |
| cat sat hat | 1 | 1 | 1 |
| cat hat | 1 | 1 | 0 |

Column totals: cat 3, sat 2, hat 2. `CountVectorizer` orders the columns alphabetically, which is why "hat" comes before "sat".

## When cleaning destroys signal

Step 3 says URLs, digits and special characters "do not add any value". That is true for some tasks and false for others:

- In week 13's SMS spam data, the most spam-indicative tokens included "www", "150p" and "18". Removing URLs and digits would delete
  them.
- "$5.00" carries meaning in a fraud detector or a budgeting app.
- Removing stop words deletes "not", which flips the sentiment of "not good".

Treat every step as a **hyperparameter**: a choice to test with cross-validation, not a fixed recipe. The second spam notebook does
exactly that: it compares lemmatisation and stemming, each with and without stop-word removal.

## Order matters

1. Remove URLs and email addresses **before** stripping punctuation, or "www.youtube.com" breaks into separate tokens first.
2. Lowercase **before** stop-word removal, because stop-word lists are lowercase.
3. Fit the vectoriser **after** all cleaning, on training text only.

## A minimal pre-processor

```python
import re

STOP = {"the", "a", "an", "is", "in", "for", "with", "i"}

def preprocess(text):
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)     # URLs first
    tokens = re.findall(r"[a-z]+", text)                   # letters only: drops digits and symbols
    return " ".join(t for t in tokens if t not in STOP)

preprocess("The cat sat in the hat! www.cats.example")      # 'cat sat hat'
```

Pass it to scikit-learn as `CountVectorizer(preprocessor=preprocess)`, so the same cleaning is applied at training and at prediction
time. Your function replaces the built-in lowercasing step, so it must lowercase the text itself, as this one does.

## The old Naive Bayes slides

The course's older Naive Bayes deck covers the same ideas with a shopping-prediction example. It builds a frequency table of the
conditions against "buy" and "no buy", turns it into a likelihood table, and uses Bayes' rule to score "buy" against "no buy". The
tables are images in the slides, so read the deck itself for the numbers. With categorical conditions instead of words, this is the
same method as week 13, and `CategoricalNB` is the matching scikit-learn class.
