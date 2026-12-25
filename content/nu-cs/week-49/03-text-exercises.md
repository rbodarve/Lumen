---
id: w49-03-text-exercises
title: "Exercises 6, 7 and 8: sentiment, story generation and question answering"
week: 49
order: 3
minutes: 30
objectives:
  - list what must stay identical between training and prediction in exercise 6
  - build exercise 7's n-gram training pairs and explain what line-by-line splitting does to them
  - predict which prompt words a word-level model silently drops
  - score extractive answers with SQuAD's exact match and F1
sources:
  - {id: nu-ccdeplrl, scope: "Exercises (CCDEPLRL_EXERCISES-main)/Exercise6.ipynb (reviews.json from GitHub, tokenize, sequence, pad, train, files for visualizing, predict new reviews); Exercise7.ipynb (Snow White text download, n-gram sequences per line, pre-padding, one-hot labels, LSTM skeleton with dropout and regularizers, 100 epochs, three prompts); Exercise8.ipynb (pip install, git config, SQuAD train[:5000], fine-tuning, five context-question pairs with expected answers); dataset/snowwhite.txt"}
verified: false
---
# Exercises 6, 7 and 8: sentiment, story generation and question answering

The last three exercises move from images to text. Exercise 6 classifies reviews, exercise 7 generates a story word by word, and exercise 8 fine-tunes a model to answer questions. The notebooks are skeletons; this lesson covers what the skeletons leave out.

## Exercise 6: sentiment

The steps are tokenize, turn texts into sequences, pad, train, export files and predict (week 43, lessons 4 and 6). Three details decide whether it works:

1. **The imports fail on current Keras.** `tensorflow.keras.preprocessing.text.Tokenizer` is gone in Keras 3; importing `keras.preprocessing.text` raises ModuleNotFoundError with Keras 3.13 (week 43, lesson 4). Use `keras.layers.TextVectorization` or your own word index.
2. **Prediction must repeat training exactly.** New reviews need the same tokenizer (fitted on the training texts only), the same OOV token, the same padding side and the same `maxlen`. A review tokenized with a fresh tokenizer gets different numbers for the same words.
3. **"Files for visualizing the network"** means the vecs.tsv and meta.tsv files for TensorFlow's Embedding Projector: one embedding vector and one word per line (week 44, lesson 5).

The data loads from a GitHub URL. The exercise folder's dataset directory has no copy of reviews.json, so the notebook needs the network.

## Exercise 7: generating a fairy tale

The notebook downloads Snow White from a third-party repository, although the exercise folder already contains a copy. The numbers below come from the local copy, so the downloaded file may give slightly different counts.

The code splits the text into lines and, for every line, makes one training pair per prefix (week 44, lesson 1):

```
line tokens [5, 9, 2, 7]  ─▶  [5, 9] [5, 9, 2] [5, 9, 2, 7]
pre-pad to max length     ─▶  [0, 0, 5, 9] [0, 5, 9, 2] [5, 9, 2, 7]
input = all but last, label = last token
```

On the local copy this gives 630 classes (629 words plus the padding index 0), 2,894 training pairs and a longest line of 16 tokens, so every input has 15 positions. The labels are one-hot: 2,894 × 630 floats, about 7.3 MB in float32. Sparse categorical cross-entropy on the integer labels would avoid building that matrix.

Two consequences of the data preparation:

- **Lines, not sentences.** The text is wrapped at about 60 characters, roughly 11 words per line. No training pair crosses a line break, so the model never learns how a sentence continues onto the next line.
- **Unknown words vanish.** The tokenizer has no OOV token, so `texts_to_sequences` silently drops words it never saw. The local text uses "looking-glass", never "mirror", and never "lived". So the prompt "The queen looked into the mirror and said" reaches the model as "the queen looked into the and said".

The model skeleton asks for Embedding → LSTM → Dropout → LSTM → Dense with an L2 regularizer → Dense softmax over 630 words (week 43, lesson 5). It trains for 100 epochs and plots only training accuracy. On 2,894 pairs, high training accuracy mostly means the model has memorized the story; there is no validation set to show otherwise.

## Exercise 8: question answering

Exercise 8 fine-tunes a pretrained model on the first 5,000 training questions of **SQuAD**, then answers five new questions. It needs the network three times: `pip install`, downloading SQuAD, and downloading the pretrained model (week 45, lesson 6). The `git config` lines with a placeholder email matter only if you push the model to the Hugging Face Hub.

SQuAD is **extractive**: every answer is a span of the given context. The model predicts a start position and an end position in the context, not free text. All five expected answers are spans of their contexts, except that question 4 expects "Sunlight" while the context says "sunlight".

That difference does not count, because SQuAD's scorer normalizes text first: lowercase, remove punctuation, remove the articles a, an and the, and collapse spaces. It then reports two scores:

- **Exact match (EM):** 1 if the normalized prediction equals the normalized answer, else 0.
- **F1:** the harmonic mean of token precision and recall between the two normalized strings.

For question 3, the prediction "the Himalayas" against the full expected answer has precision 1 and recall 1/12, so F1 = 2/13 ≈ 0.154 and EM = 0. The prediction "2009 to 2017" against "from 2009 to 2017" gets F1 = 0.857.

Two smaller issues: question 4's variable is `Question4` while the others are lower-case, so a loop over `question1`…`question5` hits a NameError. And SQuAD stores its questions grouped by Wikipedia article, so `train[:5000]` covers only the first few articles, not a random sample.

## What to keep

- Tokenize prediction inputs with the training tokenizer, OOV token and padding settings.
- Exercise 7's pairs never cross a line break, and words outside the vocabulary are dropped without warning.
- SQuAD answers are spans; score them with normalized exact match and token F1.
- Taking the first N rows of a data set is not a random sample.
