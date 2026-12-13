---
id: w09-05-vector-search-hybrid
title: "Vector search and hybrid retrieval"
week: 9
order: 5
minutes: 55
objectives:
  - implement exact top-k search and know when it stops being enough
  - describe approximate nearest neighbour indexes and the recall/latency trade-off
  - score documents with BM25 and explain each term
  - combine lexical and vector results with reciprocal rank fusion
  - apply metadata filters, reranking and diversity selection
sources:
  - {id: mllm-rag-basics, scope: "Retrieval: vector search, hybrid search and reranking", page: 1}
  - {id: eyan-search-query-matching, scope: "Embedding-based matching; its pitfalls and 'start lexical, then embeddings' on p.12 (optional)", page: 7}
verified: true
---
# Vector search and hybrid retrieval

You have chunk vectors (lesson 4). Now: given a query vector, find the best chunks, fast, and combine that
with old-fashioned keyword search, which is still better at the things embeddings are bad at.

## Exact search is a matrix multiplication

With normalised vectors, similarity is a dot product, so scoring *every* chunk is one matrix product:

```python
scores = matrix @ query_vector        # (n_chunks, dim) @ (dim,) -> (n_chunks,)
top = np.argsort(-scores)[:k]
```

For 400,000 chunks at 384 dimensions this is ~150M multiply-adds: a few tens of milliseconds in NumPy, and
**exact**. Don't reach for a vector database before you need one; a NumPy array plus a pickle file is a
legitimate production index at small scale, and it makes evaluation trivial.

## Approximate nearest neighbours

Beyond a few million vectors, or under tight latency budgets, exact search costs too much. **ANN** indexes
trade a little **recall** (the fraction of true top-k they find) for a lot of speed:

| Index | Idea | Notes |
|---|---|---|
| **HNSW** | a navigable small-world graph; greedily walk towards the query | the default; fast, high recall, memory-hungry |
| **IVF** | cluster vectors; search only the nearest `nprobe` clusters | smaller memory, tune `nprobe` for recall |
| **PQ / quantisation** | compress vectors into codes | big memory savings, some accuracy loss; often combined with IVF |

Every ANN index has a knob (`ef_search`, `nprobe`) that trades recall for latency. **Measure recall against
exact search** on your own data before trusting it: a "99% recall" claim on a benchmark corpus says little
about yours.

Vector databases (FAISS as a library; Chroma, Qdrant, Weaviate, pgvector as services) wrap these indexes
with persistence, metadata filtering and updates. `pgvector` deserves a special mention: if your data is
already in PostgreSQL, keeping vectors there avoids a second system entirely.

## Metadata filtering

Real queries are rarely "search everything": they're "search documents this user may see, in this
language, from the last year". Two orders:

- **Pre-filter**: restrict the candidate set, then search. Exact, but can be slow if the filter is complex,
  and ANN indexes don't always support it well.
- **Post-filter**: search, then drop non-matching results. Fast, but you may end up with fewer than `k`
  results, or none, when the filter is selective.

Permissions must always be enforced as a *pre*-filter or at the data layer. A retrieval system that shows a
user someone else's document is a data breach, regardless of how good the ranking was.

## BM25: lexical scoring

BM25 is the classic keyword ranking function, and still a strong baseline:

$$\text{BM25}(q, d) = \sum_{t \in q} \text{IDF}(t) \cdot \frac{f(t, d)\,(k_1 + 1)}{f(t, d) + k_1\left(1 - b + b\frac{|d|}{\text{avgdl}}\right)}$$

- $f(t,d)$: how often the term appears in the document, with **saturation** — the 10th occurrence adds
  much less than the 2nd ($k_1 \approx 1.5$ controls this).
- $|d| / \text{avgdl}$: **length normalisation**, so long documents don't win by containing everything
  ($b \approx 0.75$).
- $\text{IDF}(t) = \log\left(\frac{N - n_t + 0.5}{n_t + 0.5} + 1\right)$: rare terms count more. On a four-document toy
  corpus, "the" scores 0.36 and an unseen word 2.30.

BM25 needs no model, no GPU and no embedding cost, handles exact identifiers perfectly, and is what
SQLite's FTS5 (which this app uses for its own search) and Elasticsearch implement.

## Hybrid: use both

Dense retrieval finds paraphrases; lexical finds exact terms. Combining them beats either. The problem is
that their scores aren't comparable (cosine in [−1, 1], BM25 unbounded), so the robust standard is
**reciprocal rank fusion**, which uses only the ranks:

$$\text{RRF}(d) = \sum_{\text{lists}} \frac{1}{k + \text{rank}_\text{list}(d)}, \qquad k \approx 60$$

A document ranked 1st in one list and 2nd in another scores $\frac{1}{61} + \frac{1}{62} = 0.0325$.
Documents found by both lists rise; documents found by only one still appear. No score calibration, no
tuning, and it's hard to beat.

## Reranking and diversity

Two more steps, both optional and both common:

- **Reranking.** Retrieve 50-100 candidates cheaply, then score each one with a **cross-encoder**: a model
  that reads query and passage *together* and is far more accurate than a dot product (and far slower,
  hence the two stages). This is usually the single biggest quality win in a RAG system.
- **Diversity (MMR).** Top-k by score often returns five near-identical chunks. **Maximal marginal
  relevance** picks greedily, balancing relevance against similarity to what's already selected:
  $\lambda \cdot \text{sim}(q, d) - (1-\lambda)\max_{s \in S}\text{sim}(d, s)$. With $\lambda = 1$ it's plain top-k;
  lower values buy coverage, which matters when the answer needs several sources.

## Summary

- Exact search is one matrix multiplication; use it until size or latency says otherwise.
- ANN (HNSW, IVF, quantisation) trades recall for speed; measure recall against exact search on your data.
- Filter by metadata, and always enforce permissions as a pre-filter.
- BM25 scores term frequency with saturation, length normalisation and IDF; unbeatable for exact terms.
- Fuse lexical and dense rankings with RRF ($1/(60 + \text{rank})$); add a cross-encoder reranker for the biggest quality gain; use MMR when you need variety.

**Read next:** the Mastering LLMs RAG talk (retrieval and reranking); Eugene Yan on query matching (optional).
