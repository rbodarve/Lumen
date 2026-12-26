---
id: w13-05-spam-filter
title: "A spam filter with MultinomialNB: duplicates, alpha, the right metrics and what the model learned"
week: 13
order: 5
minutes: 45
objectives:
  - build a text-classification pipeline (vectorizer + MultinomialNB) on the course's SMS spam data
  - detect duplicate messages that leak between train and test, and remove them before splitting
  - judge a spam filter by precision and recall, not accuracy alone
  - read the most spam-indicative words from feature_log_prob_
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/Spam_Filter_using_Naive_Bayes.ipynb (load, clean, split, TF-IDF features, MultinomialNB, accuracy, confusion matrix)"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/Spam_Filter_using_the_Multinomial_Naive_Bayes_algorithm.ipynb (EDA, duplicates, split, preprocessing, alpha=0.1, balanced accuracy, precision, recall)"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/spam.csv (downloaded by both notebooks from the course's GitHub repository)"}
verified: false
---
# A spam filter with MultinomialNB: duplicates, alpha, the right metrics and what the model learned

Both course spam notebooks use the same file, `spam.csv`: 5 572 SMS messages labelled ham (4 825) or spam (747). The notebooks
download it from the course's GitHub repository. Lumen's library does not include the file, so download it once if you want to run the
code offline. This lesson builds the filter, compares the two notebooks' choices, and finds a data problem that the second notebook
spots but does not fix.

## Loading

The notebooks read it with `encoding="latin-1"`. It has two useful columns (`v1` = label, `v2` = text) plus three nearly empty "Unnamed" ones.

```python
import pandas as pd
df = pd.read_csv("spam.csv", encoding="latin-1").iloc[:, :2]
df.columns = ["label", "text"]
y = (df["label"] == "spam").astype(int)
```

## The first notebook's pipeline

The first notebook splits 70/30 (`random_state=1`), converts text with `TfidfVectorizer(stop_words="english", max_df=0.5)` and fits
`MultinomialNB()`. As one pipeline:

```python
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

model = make_pipeline(TfidfVectorizer(stop_words="english", max_df=0.5), MultinomialNB())
```

On its split, with the raw message text as input, the test results are:

| Features | Accuracy | Spam precision | Spam recall |
|---|---|---|---|
| Everyone is ham (baseline) | 87.0% | n/a | 0 |
| TF-IDF, stop words removed (notebook 1) | 96.8% | 1.000 | 0.757 |
| Plain counts (`CountVectorizer()`) | 98.3% | 0.957 | 0.913 |

The notebook first strips non-letters, removes stop words and stems. With that cleaning it reports 97.2% for TF-IDF (precision 0.994,
recall 0.789) and 98.5% for counts (precision 0.962, recall 0.922). The pattern is the same.

Accuracy alone hides the story. In the table, notebook 1's settings never flag a real message as spam (precision 1.0), but they let a quarter of the
spam through. Counts catch 91% of spam at the cost of 9 false alarms in 1 454 real messages.

Which matters more? A real message lost in the spam folder (false positive) usually costs more than one spam reaching the inbox.
So spam filters often favour precision. Report both numbers and let the use case decide, as week 11 did with thresholds.

## A hidden leak: duplicate messages

The second notebook checks for duplicates first, and finds many. In the full file, **403** messages are exact copies of an earlier
one, typically chain messages and bulk spam. With the first notebook's random split, **169 of the 1 672 test messages** also appear
word for word in the training set. The model is partly tested on messages it has already memorised.

The second notebook builds a deduplicated frame, `df_no_dup`, but then splits the original `df`. So its duplicates stay in: 167 of its
1 672 test messages also appear in its training set. It has a second slip. It cleans and stems the training text, but passes the test
text to the vectorizer uncleaned. A training stem such as "crazi" can then never match "crazy" in a test message. A pipeline prevents
this, because it applies the same steps to both.

Drop duplicates **before** splitting, and split the frame you deduplicated:

```python
dd = df.drop_duplicates(subset="text")      # 5 169 messages remain
```

On the deduplicated data (70/30, with the second notebook's `random_state=0`) and counts of the raw text:

| alpha | Accuracy | Spam precision | Spam recall |
|---|---|---|---|
| 1.0 (default) | 98.3% | 0.974 | 0.900 |
| 0.1 (notebook 2's value) | 98.5% | 0.965 | 0.919 |
| 0.01 | 98.4% | 0.965 | 0.914 |

The 5-fold cross-validated accuracy with alpha 1.0 is 98.4%. Here deduplication barely changed the score, but on other datasets
duplicates can inflate it a lot. Check for them every time.

`alpha` is lesson 2's smoothing pseudo-count. Smaller values trust the observed counts more. The differences here are a few
messages, too small to choose reliably from one split. Tune alpha with cross-validation.

## What did the model learn?

For each word, `feature_log_prob_` holds ln P(word | class). The difference between the spam and ham rows says how much a word
pushes towards spam:

```python
nb = model[-1]
vocab = model[0].get_feature_names_out()
spamminess = nb.feature_log_prob_[1] - nb.feature_log_prob_[0]
vocab[spamminess.argsort()[-8:]]
# ['18', 'www', 'tone', 'co', 'guaranteed', '150p', 'prize', 'claim']
```

Prizes, claims, ringtones, web addresses, a per-message price (150p) and "18" (as in "18+") are classic SMS-spam markers. Note that
numbers and "www" survive only because the default tokeniser keeps them. Lesson 3 warned against cleaning them away.

## Overconfident probabilities

The model is certain about almost everything. For 91.7% of test messages (1 422), P(spam) is below 0.01 or above 0.99. If those
probabilities were right, fewer than 1 of the 1 422 decisions would be wrong. In fact 11 are. "Free entry! Win a
prize now, call" gets 1.0000, and "Are we still on for lunch today?" gets 0.0001. That is the naive independence assumption at work:
each correlated spam word is counted as separate evidence, so the evidence is over-counted. Use Naive Bayes' **ranking** and its class
decisions. Do not read its probabilities as calibrated risks.
