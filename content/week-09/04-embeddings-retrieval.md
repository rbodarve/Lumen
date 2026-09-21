---
id: w09-04-embeddings-retrieval
title: "Embeddings for retrieval"
week: 9
order: 4
minutes: 50
objectives:
  - explain how sentence embeddings are trained and why cosine similarity works on them
  - chunk documents sensibly, with overlap and useful context
  - choose an embedding model by dimension, quality, licence and language
  - estimate storage and embedding cost for a corpus
  - know when lexical search still beats embeddings
sources:
  - {id: mllm-rag-basics, scope: "Embeddings and chunking sections of the talk", page: 1}
  - {id: fsdl-augmented-lms, scope: "Embeddings for retrieval; relevance and indexes on p.5", page: 4}
verified: false
---
# Embeddings for retrieval

Week 7 built word embeddings and showed that transformer layers produce *contextual* vectors. Retrieval
needs one vector per **chunk of text**, so that "how do I get a refund?" lands near a passage about refund
policy even though they share almost no words. This lesson covers producing those vectors; lesson 5
searches them, and lesson 6 assembles the pipeline.

## Sentence embeddings

A sentence-embedding model is usually an encoder (BERT-style, week 7) whose token vectors are **pooled**
(mean, or a special `[CLS]` token) into one vector per text, then trained with a **contrastive** objective:
pull matching pairs (question and its answer, title and body, paraphrases) together, push everything else
apart. The "everything else" is usually the other items in the batch, which is cheap and effective:
**in-batch negatives**.

The result: texts that mean similar things get vectors pointing in similar directions. Vectors are almost
always **L2-normalised**, so cosine similarity is just a dot product (week 3), and ranking by dot product
is a single matrix multiplication.

**Asymmetric search.** Questions and documents don't look alike. Many models are trained with distinct
prefixes for each role (e.g. `"query: ..."` and `"passage: ..."`). Using the wrong prefix, or none, quietly
costs accuracy; read the model card.

Typical open models (all need a one-time download, so they're beyond this offline course's exercises):
384-dimensional small ones (fast, surprisingly good), 768 for mid-size, 1024-4096 for the largest. Hosted
APIs offer 1536-3072 dimensions. Bigger is not automatically better: check a benchmark for *your* domain
and language, and check the licence.

## Chunking

Embedding a whole document gives one vague vector; embedding single sentences loses context. So split.

| Strategy | How | When |
|---|---|---|
| Fixed size | ~200-500 tokens, 10-20% overlap | the default; simple and robust |
| Structural | by heading, section, function, table row | documents with real structure (Markdown, code, HTML) |
| Sentence/semantic | group sentences until the topic shifts | prose without headings; costs more to compute |

Practical points:

- **Overlap** (a sentence or two) keeps an answer that straddles a boundary retrievable.
- **Keep the chunk self-contained**: prepend the document title and section heading to the chunk text
  before embedding. A chunk saying "It costs 20 euros per month" is useless without knowing what "it" is.
- **Store metadata** with each chunk: source document, section, date, permissions, URL. Retrieval needs it
  for filtering and citation (lesson 6).
- **Match chunk size to the answer**: FAQ answers are short, legal clauses long. If your answers keep
  getting cut in half, your chunks are too small.

## Cost and storage

For a corpus of 1M chunks:

| Dimension | float32 | float16 | int8 |
|---|---|---|---|
| 384 | 1.5 GB | 0.8 GB | 0.4 GB |
| 768 | 3.1 GB | 1.5 GB | 0.8 GB |
| 1536 | 6.1 GB | 3.1 GB | 1.5 GB |

Embedding those chunks at ~250 tokens each is 250M tokens: a few dollars at typical API prices, or free on
your own hardware for a small model. Re-embedding the whole corpus is the cost you pay whenever you change
the model, so pick one you can live with, and keep the raw text to re-embed from.

**Half precision or int8 quantisation** typically costs very little accuracy and halves or quarters the
memory; this is standard at scale.

## Embeddings aren't always the answer

Lexical search (BM25, next lesson) still wins for exact identifiers, rare words, codes, names and quoted
phrases: "ORD-123456", "error E1042", a specific person's surname. Embeddings smooth over exactly the
details that make those queries work. The practical answer is usually **both** (hybrid search, lesson 5).

Also watch for **domain mismatch**: a model trained on web text may not separate your legal or medical
jargon well. Test on your own questions before committing; that's a small evaluation set, and you'll want
it for week 11 anyway.

## What we'll use here

A neural embedding model needs a download, so the exercises use **TF-IDF vectors** (week 5) as stand-in
embeddings: same shapes, same cosine similarity, same pipeline, no network. Everything you build
transfers: swapping in a real model is one function call. The difference you'll feel is synonyms — TF-IDF
can't match "refund" to "money back", which is exactly why neural embeddings exist.

## Summary

- Sentence embeddings pool token vectors and train contrastively with in-batch negatives; normalise, then cosine = dot product.
- Use the model's query/passage prefixes when it has them.
- Chunk at ~200-500 tokens with overlap, prepend title/heading context, store metadata, match size to answers.
- 1M chunks at 768 dimensions ≈ 3.1 GB in float32, 1.5 GB in float16; re-embedding is the cost of changing model.
- Lexical search still beats embeddings for IDs, codes and rare terms: use both.

**Read next:** the Mastering LLMs "RAG basics" talk (embeddings and chunking); the FSDL augmented-LMs lecture's retrieval section.
