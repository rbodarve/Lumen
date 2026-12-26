---
id: w13-04-tf-idf
title: "TF-IDF: weighting words by how informative they are, and why scikit-learn's numbers differ from the notebook's"
week: 13
order: 4
minutes: 40
objectives:
  - compute term frequency, inverse document frequency and TF-IDF by hand
  - explain why a word that appears in every document gets weight zero (or one)
  - "reproduce scikit-learn's TfidfVectorizer values: smoothed IDF, raw counts and L2 normalisation"
  - choose between counts and TF-IDF as input to Naive Bayes
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/CountVectorizer_vs_TfidfVectorizer.ipynb (TfidfVectorizer, example 1: TF and IDF tables)"}
verified: false
---
# TF-IDF: weighting words by how informative they are, and why scikit-learn's numbers differ from the notebook's

Raw counts treat every word alike. But a word that appears in almost every document tells you little about any one of them.
**TF-IDF** (term frequency × inverse document frequency) down-weights such words. The course's vectorizer notebook works an example
by hand and then calls `TfidfVectorizer`. The two sets of numbers do not match. This lesson explains both.

## The notebook's example

After lowercasing, removing stop words and lemmatising, the notebook has three short documents:

| Doc | Words |
|---|---|
| 1 | go rain today |
| 2 | go office today |
| 3 | go watch football match |

**Term frequency** (TF) in the notebook is a word's count divided by the document's length. Each word in doc 1 has TF = 1/3. Each
word in doc 3 has TF = 1/4.

**Inverse document frequency** (IDF) in the notebook is

```
IDF(word) = log10( number of documents / number of documents containing the word )
```

| Word | Documents containing it | IDF |
|---|---|---|
| go | 3 | log10(3/3) = 0 |
| today | 2 | log10(3/2) = 0.176 |
| rain, office, watch, football, match | 1 | log10(3/1) = 0.477 |

The notebook writes only "log", but its numbers are base-10 logarithms. The base scales every IDF by the same factor, so it does not
change which words weigh most.

TF-IDF is the product. For doc 1: go 1/3 × 0 = **0**, today 1/3 × 0.176 = **0.059**, rain 1/3 × 0.477 = **0.159**.

The weights match intuition. "go" appears everywhere, so it says nothing and gets 0. "rain" appears only in doc 1, so it
characterises doc 1 best.

## What TfidfVectorizer actually computes

Run scikit-learn on the same three documents and doc 1 becomes go **0.425**, today **0.548**, rain **0.720**. Three defaults
explain most of the difference. scikit-learn also uses the natural logarithm.

**1. Smoothed IDF** (`smooth_idf=True`):

```
IDF(word) = ln( (1 + n) / (1 + df) ) + 1
```

It pretends one extra document contains every word, which avoids dividing by zero. The **+1** at the end means a word in every
document keeps weight 1 instead of 0. For our words: go 1.0, today 1.288, rare words 1.693.

**2. Raw counts as TF.** scikit-learn multiplies the IDF by the **count**, not count/length.

**3. L2 normalisation** (`norm="l2"`). Each document's vector is divided by its length, √(Σ values²). Doc 1 is (go 1.0, today
1.288, rain 1.693), with length √(1 + 1.659 + 2.866) = 2.351. Dividing gives 0.425, 0.548 and 0.720. Normalisation makes long and
short documents comparable. It also replaces the notebook's division by document length.

Even `smooth_idf=False, norm=None` does not reproduce the notebook's numbers. scikit-learn's unsmoothed formula uses ln and still adds 1
(ln(n/df) + 1), so "go" gets 1.0, not 0. There are many TF-IDF variants. When you compare numbers across tools, check which one
each uses.

| Setting | IDF of "go" | IDF of "rain" |
|---|---|---|
| Notebook formula log10(n/df) | 0 | 0.477 |
| scikit-learn `smooth_idf=False` | 1.0 | 2.099 |
| scikit-learn default (smoothed) | 1.0 | 1.693 |

## Fit on training documents only

IDF is a statistic of the corpus, like a mean. Learn it from training messages only, and reuse it for test messages
(`fit_transform` on train, `transform` on test). The course's first spam notebook does this correctly. A pipeline does it
automatically.

## Counts or TF-IDF for Naive Bayes?

`MultinomialNB` is defined for **counts**: its probabilities come from how often each word occurs. Feeding it TF-IDF values works in
practice, because they are non-negative "pseudo-counts", but the probabilistic story no longer holds exactly. On the course's SMS
data (lesson 5), plain counts beat the first notebook's TF-IDF settings, mostly on spam recall, and that notebook reports the same result. So do
not rely on the vectorizer notebook's general claim that TF-IDF is better. TF-IDF matters more for models that
compare documents by distance or angle: KNN with cosine similarity, search engines, and linear classifiers.

## Useful TfidfVectorizer options

- `max_df=0.5`: drop words appearing in more than half of the documents. That is a corpus-specific stop-word list. The spam notebook
  uses it.
- `min_df=2`: drop words seen in fewer than two documents, usually typos.
- `sublinear_tf=True`: use 1 + ln(count), so a word repeated 20 times does not dominate.
