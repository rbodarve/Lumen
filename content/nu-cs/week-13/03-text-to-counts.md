---
id: w13-03-text-to-counts
title: "From text to numbers: tokenising, stop words, stemming and CountVectorizer"
week: 13
order: 3
minutes: 40
objectives:
  - turn a list of documents into a document-term count matrix with CountVectorizer
  - predict what the default tokeniser keeps and drops
  - decide when to remove stop words and when to stem or lemmatise
  - fit the vocabulary on training text only and handle unseen words
sources:
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/CountVectorizer_vs_TfidfVectorizer.ipynb (Count Vectorizer examples 1-3: lowercase, stop words, lemmatisation, cleaning tweets)"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/NLP Text pre-processing techniques.pdf"}
  - {id: nu-ccmaclrl, scope: "6 - Naive Bayes/implementation/Spam_Filter_using_the_Multinomial_Naive_Bayes_algorithm.ipynb (step 5: preprocessing, stemming versus lemmatisation)"}
verified: false
---
# From text to numbers: tokenising, stop words, stemming and CountVectorizer

Lesson 2 counted words by hand. A real spam filter needs those counts for thousands of messages and words. scikit-learn's
`CountVectorizer` builds them: one row per document, one column per vocabulary word, each cell a count. The course's vectorizer
notebook shows it, together with the cleaning steps that usually come first. This lesson explains what each step does and which ones
matter for Naive Bayes.

## The document-term matrix

```python
from sklearn.feature_extraction.text import CountVectorizer

docs = ["I love the smell of fresh flowers in the spring",
        "Go to the office today",
        "A B c dog Dog DOG"]
cv = CountVectorizer()
X = cv.fit_transform(docs)          # a sparse matrix, 3 rows × 13 columns
cv.get_feature_names_out()
# ['dog', 'flowers', 'fresh', 'go', 'in', 'love', 'of', 'office', 'smell', 'spring', 'the', 'to', 'today']
```

Things to notice:

- **Lowercase by default.** "dog", "Dog" and "DOG" are one column; the third row has a count of 3 there. The notebook's comment
  makes the same point (`lowercase=True`).
- **One-letter tokens vanish.** "I", "A", "B" and "c" are not in the vocabulary. The default `token_pattern` keeps only tokens of
  two or more letters or digits. For most text that is fine. For text where "C" or "R" means a programming language, it is not.
- **Punctuation splits tokens** and is dropped.
- **The result is sparse.** Most cells are 0, so scikit-learn stores only the nonzero ones. A spam corpus with 8 000 words and
  5 000 messages would otherwise need 40 million cells.

`fit` learns the vocabulary; `transform` counts. Fit on the **training** messages only. At prediction time, `transform` ignores
words it has never seen. No error is raised, and those words simply contribute nothing.

## Stop words

Stop words are very common words ("the", "of", "to") that carry little topic information. `CountVectorizer(stop_words="english")`
removes scikit-learn's built-in list of 318 words. On the three documents above, "go", "in", "of", "the" and "to" disappear.

Be careful: the list includes "not". For sentiment ("not good") removing it destroys meaning. For spam filtering, the course's second
spam notebook compares both choices instead of assuming. That is the right habit. Removing stop words is a hyperparameter, and you
can check it with cross-validation.

## Normalising words: stemming and lemmatisation

"win", "wins", "winning" and "won" are four columns unless you merge them.

- **Stemming** chops suffixes by rule: "winning" → "win", "studies" → "studi". It is fast and crude, and the result need not be a
  real word.
- **Lemmatisation** maps a word to its dictionary form using vocabulary and part of speech: "won" → "win" (as a verb), "better" →
  "good" (as an adjective). It is slower and more accurate.

The notebooks use NLTK's `WordNetLemmatizer` and stemmers. NLTK is not part of this course's Python environment, and its word lists
need a separate download, so treat those cells as reading. For short English messages, both techniques usually change accuracy by
only a little. Their main benefit is a smaller vocabulary.

## Cleaning steps from the tweet example

The notebook's tweet example lowercases, removes stop words, links, email addresses, punctuation and special characters, then
lemmatises. A few cautions:

1. **Order matters.** Remove links *before* splitting on punctuation, or "https://win.example" becomes the tokens "https", "win" and
   "example". The second spam notebook makes a form of this mistake. It deletes punctuation first, so its later search for `https://` never
   finds a link.
2. **Some "noise" is signal.** In SMS spam, numbers, "£" and "www" are strong spam clues. A cleaner that strips all digits throws
   them away, and both spam notebooks do that. Lesson 5 shows that the top spam words include "150p" and "www".
3. **The tweet dataset is downloaded** from the Hugging Face hub (`hf://` path), so that example does not run offline. Its last
   `CountVectorizer` cell also fits `data1` (the ten proverbs) instead of the cleaned tweets.

## n-grams: a little word order back

`CountVectorizer(ngram_range=(1, 2))` adds pairs of adjacent words ("free entry", "call now") as extra columns. That restores some of
the word order Naive Bayes ignores, at the cost of a much larger vocabulary.
