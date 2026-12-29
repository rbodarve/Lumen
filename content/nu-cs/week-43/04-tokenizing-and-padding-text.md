---
id: w43-04-tokenizing-and-padding-text
title: Tokenizing and padding text
week: 43
order: 4
minutes: 30
objectives:
  - build a word index by frequency and turn sentences into integer sequences, with and without an OOV token
  - explain why index 0 is never a word
  - pad and truncate sequences at the start or the end, and name the defaults
  - correct the deck's anagram argument and its padding figures
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Introduction to Natural Language Processing.pdf (what NLP is, anagram stressed/desserts, words as numbers, Tokenizer, fit_on_texts, word_index, word order matters, texts_to_sequences, OOV token, padding and truncating examples, pad_sequences options, summary)"}
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/python_notebooks/01_tokenization.ipynb, 02_padding.ipynb, 03_preparing_larger_text_corpus.ipynb (six sentences, num_words=100, <OOV>, pad_sequences with maxlen 15 and 3, padding='post', Amazon and Yelp reviews CSV)"}
verified: false
---
# Tokenizing and padding text

A network takes numbers, so text must become numbers first. The NLP deck and three notebooks do this in three steps:

```text
sentences ──fit_on_texts──▶ word index {word: number}
          ──texts_to_sequences──▶ lists of numbers (different lengths)
          ──pad_sequences──▶ one array, every row the same length
```

## Letters or words?

The deck argues against numbering letters: "stressed" and "desserts" are anagrams, so a network "sees these two words as the same input". That is only true if the model ignores order, for example if it counts letters. As a sequence, s-t-r-e-s-s-e-d and d-e-s-s-e-r-t-s are different inputs. Character-level models exist and work. Modern language models use **subword** tokens, between letters and words. The deck's real point holds: whole words are a simple unit that already carries meaning.

## The word index

`Tokenizer.fit_on_texts` lowercases the text, removes punctuation such as `,` `!` `?` and splits on spaces. It then numbers the words by how often they occur, most frequent first; ties keep their order of first appearance. With `oov_token="<OOV>"`, the OOV token gets number 1.

For the notebook's six sentences, the index starts `<OOV>: 1, your: 2, ice: 3, cream: 4, my: 5`. "your" appears four times, "ice" and "cream" three times each. Note three details:

- "dog" and "dogs" get different numbers, and so do "ice cream" and "icecream".
- The apostrophe is not removed, so "isn't" is one word.
- `num_words=100` does not shorten `word_index`. It only changes `texts_to_sequences`: a word with index 100 or higher becomes the OOV number 1, or is dropped if there is no OOV token.

**Index 0 is never a word.** It is kept for padding. That is why the next-word notebook uses `len(word_index) + 1` as the vocabulary size.

## Unknown words

`texts_to_sequences` replaces each word by its number. With an OOV token, an unknown word becomes 1. Without one, the word is silently dropped. "I like hot chocolate" becomes `[1, 13, 1, 9]` with the notebook's index: "I" and "hot" were never seen. Without the OOV token it would become `[13, 9]`, and the model could not tell that anything was missing.

## Padding and truncating

`pad_sequences` fills short sequences with 0 and cuts long ones. The defaults are `padding='pre'` and `truncating='pre'`: zeros go at the start, and cutting removes words from the start. Without `maxlen`, every row gets the length of the longest sequence.

The deck's figures do not show these defaults. They pad "I like hot chocolate" with zeros at the end, and they cut the long sentence to its first 10 words. Those are `padding='post'` and `truncating='post'`. With the defaults, `maxlen=10` and the deck's numbers, the short sentence becomes `[0, 0, 0, 0, 0, 0, 4, 2, 5, 6]`, and the long one keeps its *last* 10 words. Which end to pad matters for recurrent models: with post-padding, the model reads many zeros after the real words.

## Two more corrections

- The deck's summary writes `tokenizer.text_to_sequences`. The method is `texts_to_sequences`.
- `Tokenizer` is legacy code. Keras 3, the version installed here, has no `keras.preprocessing.text` module. Current Keras uses the `TextVectorization` layer for the same job; `pad_sequences` still exists as `keras.utils.pad_sequences`.

## Summary

- The word index numbers words by frequency; OOV is 1, and 0 is kept for padding.
- Without an OOV token, unknown words disappear without a trace.
- `pad_sequences` pads and truncates at the start by default.
- Fit the tokenizer on training text only; test words it has not seen become OOV.
