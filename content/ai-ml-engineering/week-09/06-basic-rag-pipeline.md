---
id: w09-06-basic-rag-pipeline
title: "A basic RAG pipeline"
week: 9
order: 6
minutes: 55
objectives:
  - assemble indexing and query-time pipelines for retrieval-augmented generation
  - build a grounded prompt with numbered citations and an abstention rule
  - separate retrieval failures from generation failures when debugging
  - measure retrieval with recall@k and generation with faithfulness
  - decide when RAG is the wrong tool
sources:
  - {id: mllm-rag-basics, scope: "Whole talk: the RAG pipeline end to end", page: 1}
  - {id: umar-rag, scope: "Whole video walkthrough (online)"}
  - {id: fsdl-augmented-lms, scope: "Why retrieval augmentation; patterns and case studies on p.8", page: 2}
verified: true
---
# A basic RAG pipeline

**Retrieval-augmented generation** is the answer to "the model doesn't know my data". Instead of training,
you *look up* relevant text and put it in the prompt. Everything this week now connects: chunking and
embeddings (lesson 4), search (lesson 5), prompting and grounding (lessons 1-2), validation (lesson 3).

## Two pipelines

**Indexing** (offline, occasionally):

```text
documents → clean → chunk → (embed) → index + metadata store
```

**Query time** (per request):

```text
question → (rewrite) → retrieve top-n → rerank → build prompt → generate → validate → answer + citations
```

Keep them apart in your code. Indexing is a batch job you re-run when documents change; query time is a
latency-sensitive path you'll optimise and cache.

## The grounded prompt

```text
You answer questions using only the sources below.

<sources>
[1] (refund-policy.md) Customers can request a refund within 30 days of purchase.
[2] (shipping.md) Standard shipping takes 3 to 5 business days.
</sources>

Answer the question using only the sources above. Cite the source number you used, like [1].
If the sources do not contain the answer, respond exactly: I don't know.

Question: How long do I have to ask for a refund?
```

Three deliberate choices:

- **Numbered chunks with their filenames.** Citations make the answer checkable, and they make retrieval
  failures visible: a wrong citation points straight at the chunk that misled the model.
- **"Only the sources above"** plus an **abstention rule**: the cheapest reduction in invented answers (lesson 1).
- **Sources near the top**, question last (lesson 1's placement).

Then validate: if the answer cites `[3]` and you only supplied two sources, reject it and retry (lesson 3's
loop). A `model_validator` that checks every citation number exists guarantees that no source is
invented. It doesn't prove that the source supports the claim; that's faithfulness, which you measure below.

## Debugging: which half failed?

When an answer is wrong, one question comes first: **was the answer in the retrieved chunks?**

| Retrieved chunks contain the answer? | Model's answer | Diagnosis | Fix |
|---|---|---|---|
| No | wrong or "I don't know" | **retrieval failure** | chunking, embeddings, hybrid search, reranking, query rewriting |
| Yes | wrong | **generation failure** | prompt, model, too many distracting chunks |
| Yes | "I don't know" | over-cautious prompt or a buried chunk | soften the abstention wording, reduce n, rerank |
| No | confident answer | grounding failure | strengthen "only the sources", validate citations |

Most teams jump to prompt tuning when the real problem is retrieval. Log the retrieved chunk ids with every
answer; without that, you're guessing.

Common retrieval fixes, in the order that usually pays off:

1. **Rerank** the top 50 with a cross-encoder (lesson 5).
2. **Hybrid search** so exact identifiers stop being missed.
3. **Better chunks**: self-contained, with headings, sized to the answers.
4. **Query rewriting**: expand abbreviations, resolve "it" from the conversation, or generate 2-3 query
   variants and fuse their results (RRF again).

## Measuring it

Split the evaluation the same way (the full treatment is week 11):

- **Retrieval**: build a small set of questions with the chunk(s) that answer them. Measure **recall@k**
  (fraction of questions whose answer chunk appears in the top k). If recall@10 is 0.6, no prompt will save you.
- **Generation**: **faithfulness** (is every claim supported by the cited chunks?) and **answer quality**
  (does it actually answer?). Start by reading 20 outputs yourself; automate later.

Track cost and latency too: retrieved context dominates the token bill, and doubling `k` doubles that part.

## When RAG is the wrong tool

- The answer needs **aggregation over everything** ("how many tickets mentioned refunds last month?"). That's
  a database query; let the model write SQL instead.
- The knowledge is **small and static** — a one-page policy fits in the prompt; skip the machinery.
- The task needs **format or style**, not facts: fine-tune (week 8).
- The corpus is **noisy or contradictory**: retrieval will faithfully deliver the contradiction. Fix the
  documents first; no retrieval trick compensates for bad sources.

Week 10 goes deeper into retrieval, tools and agents; week 11 covers evaluation and week 12 production concerns.

## Summary

- Indexing (clean → chunk → embed → index) and query time (retrieve → rerank → prompt → generate → validate) are separate pipelines.
- Ground the prompt: numbered sources with filenames, "use only these", an abstention rule, question last.
- Validate citations; retry on validation failure.
- Diagnose retrieval vs generation failures by checking whether the answer was in the retrieved chunks; log chunk ids.
- Measure recall@k for retrieval and faithfulness for generation; watch context cost.
- RAG isn't for aggregation, tiny static knowledge, style, or contradictory corpora.

**Read / watch next:** the Mastering LLMs RAG basics talk; Umar Jamil's RAG video (online); the FSDL augmented-LMs lecture.
