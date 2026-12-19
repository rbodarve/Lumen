---
id: w07-01-text-to-vectors
title: "From text to vectors: preprocessing, word embeddings and CBOW"
week: 7
order: 1
minutes: 45
objectives:
  - clean a short text with the classic preprocessing steps
  - say when those steps help and when a modern pipeline skips them
  - compare integers, one-hot vectors and word embeddings as word representations
  - build the training pairs of the continuous bag-of-words (CBOW) model
sources:
  - {id: dlai-slides-nlp, scope: "C1_W1.pdf p. 30-37 (preprocessing); C2_W4.pdf p. 6-18 (basic word representations, word embeddings), p. 24-31 (continuous bag-of-words)"}
verified: false
---
# From text to vectors: preprocessing, word embeddings and CBOW

A neural network computes with numbers. Text is a sequence of characters. This week starts with the bridge between the two: first clean
the text, then turn each word into a vector. The rest of the week (attention, the transformer, pretrained models) works on those vectors.

## Classic preprocessing

The slides clean one tweet: `@YMourri and @AndrewYNg are tuning a GREAT AI model at https://deeplearning.ai!!!` (C1_W1.pdf p. 32-36).
Four steps remove what a simple model cannot use:

| Step | What goes | The tweet after the step |
|---|---|---|
| 1. stop words and punctuation | `and`, `are`, `a`, `at`, `!!!` | `@YMourri @AndrewYNg tuning GREAT AI model https://deeplearning.ai` |
| 2. handles and URLs | `@YMourri`, `@AndrewYNg`, the link | `tuning GREAT AI model` |
| 3. stemming | word endings: `tuning`, `tuned` and `tune` become one stem | `tun GREAT AI model` |
| 4. lowercasing | capitals: `GREAT`, `Great` and `great` become one word | `[tun, great, ai, model]` |

**Stop words** are very common words such as `and`, `is` and `a`. **Stemming** cuts a word back to a common stem. The slide's stem is
`tun`. Stemmers differ: the widely used Porter algorithm puts an `e` back on short stems like this one and gives `tune`. Both are fine,
as long as one pipeline uses one stemmer everywhere.

The benefit (C1_W1.pdf p. 37): less unnecessary information, so a smaller vocabulary and faster training. This matters for models that
count words, such as the sentiment classifiers of that course.

**When to skip it.** A modern language model reads the raw text. Its tokenizer splits rare words into subword pieces, so it needs no
stemming. It keeps stop words, case and punctuation, because they carry meaning: `not good` loses its meaning without `not`, and
`US` is not `us`. Clean text for a counting model. Do not clean it for a transformer.

## Three ways to represent a word

| Representation | Example for `happy` | Plus | Minus |
|---|---|---|---|
| integer | its index, for example 621 | simple | the order means nothing: is `happy` (621) "less than" `zebra` (1000)? |
| one-hot vector | a vector of vocabulary length with one 1 at row 621 | no fake order | huge (10 000 to 1 million rows), and all words are equally far apart |
| word embedding | a dense vector of about 100 to 1000 numbers | small, and similar words are near each other | must be learned |

(C2_W4.pdf p. 8-16.) The weak point of one-hot vectors is subtle. The distance from `paper` to `excited` equals the distance from
`paper` to `happy` and from `excited` to `happy` (p. 12). The vectors hold no meaning at all.

An embedding places words in a space where directions mean something. The slides use two hand-made axes: negative to positive, and
abstract to concrete (p. 15). `happy` (1.75, -0.81) and `excited` (2.31, -0.54) end up close together. `rage` (-2.52, -0.54) ends up far
away. Real embeddings have hundreds of axes, and no person names them. Two uses follow from the geometry (p. 16):

- **semantic distance:** `forest` is nearer to `tree` than to `ticket`.
- **analogies:** Paris is to France as Rome is to ? The answer is the word nearest to France - Paris + Rome.

The names are used loosely (p. 17). "Word vectors" can mean any of the three representations. "Word embeddings" means the dense,
learned ones.

## Learning embeddings: continuous bag-of-words

The embeddings come from a task that needs no labels: predict a word from its neighbours. In "The little ? is barking", the gap is
probably `dog`, `puppy` or `hound` (C2_W4.pdf p. 26). Words that fit the same gaps get similar vectors.

**CBOW** (Mikolov et al., 2013) turns a corpus into training examples with a sliding window (p. 27-28):

- the **center word** is the word to predict;
- the **context words** are the $C$ words on each side of it. $C$ is the context half-size, so the window holds $2C + 1$ words.

For "I am happy because I am learning" with $C = 2$:

| Context words | Center word |
|---|---|
| I, am, because, I | happy |
| am, happy, I, am | because |
| happy, because, am, learning | I |

The window starts at the first word that has $C$ words on both sides. The model averages the embeddings of the context words and
predicts the center word with a softmax over the vocabulary. After training, the weights of the embedding layer are the word vectors.
The model itself is thrown away.

```python
def cbow_pairs(tokens, C=2):
    """Every (context words, center word) pair with C words on each side."""
    return [(tokens[i - C:i] + tokens[i + 1:i + C + 1], tokens[i])
            for i in range(C, len(tokens) - C)]

print(cbow_pairs("I am happy because I am learning".split()))
# [(['I', 'am', 'because', 'I'], 'happy'), (['am', 'happy', 'I', 'am'], 'because'), (['happy', 'because', 'am', 'learning'], 'I')]
```

The same idea, "learn a vector from the words around it", grows into the transformer this week. A transformer gives each word a
*different* vector in each sentence. CBOW gives `bank` one vector, whether the sentence is about rivers or money.

## Summary

- Classic preprocessing removes stop words, punctuation, handles and URLs, then stems and lowercases. It shrinks the vocabulary of
  counting models. Transformers read raw text instead.
- Integers imply a false order. One-hot vectors are huge and hold no meaning. Embeddings are small, and their geometry holds meaning.
- CBOW learns embeddings by predicting a center word from $C$ context words on each side.
- CBOW gives one vector per word. Contextual models (lesson 4) give one vector per word *in each sentence*.
