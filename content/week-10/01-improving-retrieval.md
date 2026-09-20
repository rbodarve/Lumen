---
id: w10-01-improving-retrieval
title: "Improving retrieval"
week: 10
order: 1
minutes: 50
objectives:
  - run the measure-diagnose-fix loop that improves a RAG system systematically
  - rewrite and expand queries, and fuse the results of several variants
  - explain HyDE and when generating a fake answer helps retrieval
  - place a reranker in a two-stage pipeline and reason about its cost
  - group failures into clusters and fix the biggest cluster first
sources:
  - {id: mllm-rag-systematic, scope: "Whole talk: systematically improving RAG applications", page: 1}
  - {id: hamel-rag-not-dead, scope: "Why retrieval quality, not context length, is usually the bottleneck (optional)", page: 1}
verified: false
---
# Improving retrieval

Week 9 built a RAG pipeline and showed the first diagnostic question: was the answer in the retrieved
chunks? This lesson is what to do when the answer is "no", in the order that pays off, and how to work
systematically rather than by guesswork.

## The loop

Improving RAG is not a matter of picking better libraries. It's a loop:

1. **Collect real questions.** From users if you have them, otherwise write 30-50 yourself, covering the
   range you expect. This is your evaluation set (week 9, and properly in week 11).
2. **Label the answer chunk** for each question, even approximately.
3. **Measure recall@k** before changing anything. Without a baseline you can't tell improvement from noise.
4. **Read the failures.** Not the average: the actual questions that failed, one by one.
5. **Cluster them** by cause, fix the biggest cluster, re-measure.

Most teams skip straight to step 5 with a guess. The failures almost always cluster into a few obvious
groups: questions about a document type you never indexed, acronyms the embedding model doesn't know,
queries needing two documents at once, answers split across a chunk boundary.

## Query rewriting

The user's words are not always the best search query.

- **Expand acronyms and jargon**: "What's our PTO policy?" → "What's our PTO (paid time off) policy?"
- **Resolve context**: in a conversation, "and for contractors?" means nothing on its own. Rewrite it
  using the previous turns into "What is the paid time off policy for contractors?"
- **Strip conversational noise**: "hey, quick one, do you happen to know whether..." adds nothing to the vector.
- **Split multi-part questions**: "What's the refund window and who approves exceptions?" is two searches.

A cheap model can do all of this in one call, and it's often the single largest retrieval improvement in a
chat product, because conversational follow-ups are otherwise unsearchable.

## Multi-query and fusion

One query gives one ranking, and embeddings are lumpy: a slightly different phrasing surfaces different
chunks. So generate 3-5 variants of the question, retrieve for each, and fuse the rankings with
**reciprocal rank fusion** (week 9):

```text
"How long do I have to return something?"
  → "return window policy"
  → "how many days to send an item back"
  → "refund deadline after purchase"
```

Chunks that several variants agree on rise to the top. The cost is a handful of extra embedding calls and
one more model call to write the variants.

**HyDE** (hypothetical document embeddings) is the same idea from the other end: ask the model to *write
the answer it expects*, then embed that fake answer and search with it. Answers look like documents, while
questions don't, so this helps when your corpus is prose. It costs a generation per query and it can
mislead when the model's guess is confidently wrong about the domain's vocabulary.

## Reranking

The biggest single quality win in most systems (week 9 named it; here's the shape):

```text
retrieve 50-100 candidates (cheap: dense + lexical, fused)
        ↓
rerank with a cross-encoder (expensive: reads query + passage together)
        ↓
keep the top 3-8 for the prompt
```

A bi-encoder (the embedding model) has to compress a passage into one vector *before* seeing the query. A
cross-encoder reads both together and can judge "does this passage answer *this* question?". That's why
it's more accurate and why it can't be precomputed: it costs one model pass per candidate. Rerankers are
small models, so 50 candidates is typically tens of milliseconds on a GPU, or a hosted API call.

The pattern generalises: **cheap and broad first, expensive and precise second**.

## Fixing the other clusters

| Failure cluster | Fix |
|---|---|
| Answer split across two chunks | larger chunks, more overlap, or merge neighbouring chunks before prompting |
| Right document, wrong section retrieved | chunk on structure (headings), prepend the heading, index a document summary alongside |
| Exact codes and IDs missed | hybrid search with BM25 (week 9) |
| Never indexed | fix ingestion: file types, permissions, stale crawl |
| Needs two documents combined | retrieve more, or decompose the question into sub-queries |
| Right chunk retrieved but answer still wrong | it's a generation problem: prompt, model, or too many distracting chunks |

Two habits worth building: **log everything** (query, rewritten query, retrieved ids, scores, the final
prompt, the answer) so a failure can be replayed; and **keep the evaluation set growing** by adding every
real failure you see as a new test case.

## Summary

- Improve RAG in a loop: real questions, labelled answer chunks, measure recall@k, read and cluster failures, fix the biggest cluster.
- Query rewriting (expand, resolve references, split, denoise) is often the biggest cheap win in chat products.
- Multi-query + RRF beats a single phrasing; HyDE searches with a hypothetical answer.
- Two-stage retrieval: retrieve 50-100 cheaply, rerank with a cross-encoder, keep 3-8.
- Match each failure cluster to its own fix; log everything so failures can be replayed.

**Read next:** "Systematically improving RAG applications" (Mastering LLMs talk); optionally Hamel Husain's "RAG is not dead".
