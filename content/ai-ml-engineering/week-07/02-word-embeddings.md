---
id: w07-02-word-embeddings
title: "Word embeddings"
week: 7
order: 2
minutes: 50
objectives:
  - explain why one-hot vectors are a poor representation and what dense embeddings fix
  - "state the distributional idea: a word is described by the contexts it appears in"
  - describe word2vec (skip-gram with negative sampling) and what its vector arithmetic showed
  - build embeddings from a co-occurrence matrix with PPMI and SVD, and rank words by cosine similarity
  - distinguish static embeddings from the contextual vectors inside a transformer
sources:
  - {id: web-alammar-illustrated-word2vec, scope: "Whole article: embeddings, skip-gram, negative sampling (online)"}
  - {id: web-voita-word-embeddings, scope: "First half: count-based methods, PMI, word2vec (online)"}
  - {id: mml-book, scope: "4.5 Singular Value Decomposition (used here to compress the co-occurrence matrix)", page: 125}
verified: true
---
# Word embeddings

Lesson 1 turned text into token IDs: integers with no meaning of their own (token 4,215 isn't "more" than
token 27). An **embedding** turns each ID into a vector of numbers that carries meaning, so that similar
words have similar vectors. It's the first layer of every language model, and the basis of the semantic
search you'll build in week 9.

## From one-hot to dense

The obvious encoding of a 50,000-word vocabulary is a **one-hot** vector: 50,000 numbers, all zero except
one. Two problems: it's enormous and wasteful, and *every pair of words is equally distant*. "cat" is as
unrelated to "kitten" as it is to "bulldozer".

An embedding instead maps each ID to a dense vector of, say, 300 numbers (or 4,096 in a large model), learned
from data. Multiplying a one-hot vector by a weight matrix just selects one row, so in practice the
embedding layer *is* a lookup table:

```python
import torch
from torch import nn
emb = nn.Embedding(num_embeddings=50_000, embedding_dim=300)   # a (50000, 300) learned table
emb(torch.tensor([4215, 17]))                                   # shape (2, 300): two rows
```

Similarity between embeddings is measured with the cosine similarity from week 3.

## The distributional idea

"You shall know a word by the company it keeps." Words that appear in the same contexts tend to mean
similar things: *cat* and *kitten* both appear near *purred*, *drank* and *chased*. So: describe each word by
the words around it, then compress that description.

**Count-based recipe** (the classic one, and exercises 1-3):

1. **Co-occurrence matrix** $C$: $C_{ij}$ = how often word $j$ appears within a window of a few words around word $i$.
2. **PPMI** re-weighting: raw counts over-value common words ("the" co-occurs with everything).
   Pointwise mutual information compares the joint probability with what independence would predict, and
   negative values are clipped to zero:

   $$\text{PPMI}(i, j) = \max\!\left(0, \log \frac{P(i, j)}{P(i)P(j)}\right)$$

3. **SVD** to compress each row from $V$ dimensions to a few dozen, keeping the strongest directions
   (week 4's PCA idea, via the singular value decomposition).

On a toy corpus of 18 short sentences about cats, dogs and people, an 8-dimensional version of this gives
cosine similarities of 0.96 between *cat* and *kitten*, and 0.91 between *dog* and *puppy*, while *cat* and *dog*
sit at 0.23. *man* and *woman* come out at 1.00, although their contexts aren't quite identical: the man drinks coffee and
the woman drinks tea. Before the compression their similarity is only 0.33; squeezing everything into 8 dimensions throws that rare
difference away. The method sees contexts, not meanings, and the compression keeps only the strongest patterns.

## word2vec

Rather than counting, **word2vec** (2013) *learns* the vectors by training a tiny network on a prediction task.
In the **skip-gram** version, the task is: given a centre word, predict the words in its window. The
network is one embedding layer and one output layer, trained with the tools of week 6; the useful product
is the embedding table, not the predictions.

Computing a softmax over 50,000 words per step is too slow, so **negative sampling** replaces it: for each
true (centre, context) pair, draw a handful of random words as negatives and train a binary classifier to
say "real pair" or "not". That turns one huge softmax into a few small sigmoids, which is why word2vec
could train on billions of words in 2013.

The famous result was arithmetic on the vectors:

$$\text{king} - \text{man} + \text{woman} \approx \text{queen}$$

Relationships such as gender, plurality and capital-of appear as consistent directions in the space.
(Later work showed these analogies are weaker and more dataset-dependent than the headlines suggested,
but the underlying geometry is real.) Embeddings also absorb the **biases** of their training text: the same
arithmetic reproduces occupational stereotypes, which is a documented problem, not a curiosity.

## Static vs contextual embeddings

word2vec gives each word **one** vector, whatever the sentence: "bank" by the river and "bank" with money
share a vector. That's a **static** embedding.

Inside a transformer, a token's vector starts as a static lookup and is then **rewritten layer by layer**
using its neighbours (that's what attention does, in the next lesson). By the upper layers, the two
"bank"s have quite different vectors. Those are **contextual** embeddings, and modern sentence-embedding
models (week 9) pool them into one vector per sentence or document for search.

So the pipeline of every LLM begins:

$$\text{text} \xrightarrow{\text{tokenizer}} \text{IDs} \xrightarrow{\text{embedding table}} \text{vectors} \xrightarrow{\text{transformer layers}} \text{contextual vectors}$$

## Summary

- One-hot vectors are huge and make every word equally dissimilar; embeddings are dense, learned lookup rows.
- Distributional idea: a word is characterised by its contexts. Count + PPMI + SVD is the classic recipe.
- word2vec learns embeddings with skip-gram and negative sampling; vector arithmetic captures relations, and inherits the data's biases.
- Static embeddings give one vector per word; transformers produce contextual vectors, which sentence models pool for search.
- Compare embeddings with cosine similarity.

**Read next:** Jay Alammar's "The Illustrated Word2vec" and Lena Voita's word embeddings notes (both online); MML section 4.5 for the SVD.
