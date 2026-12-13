---
id: w12-01-genai-platform
title: "The architecture of a GenAI platform"
week: 12
order: 1
minutes: 50
objectives:
  - name the layers of a production GenAI system and the order to build them
  - place retrieval, guardrails, routing, caching and orchestration in a request path
  - decide which layer a new requirement belongs to
  - design the observability that makes the system debuggable
  - resist adding layers before the measurement says you need them
sources:
  - {id: chip-genai-platform, scope: "Steps 1-5 from Enhance Context (p.2) through complex logic; observability and orchestration", page: 2}
  - {id: fsdl-l5-deployment, scope: "Build a prototype; separate model from UI on p.5 (dated: principles, not tooling)", page: 2}
verified: true
---
# The architecture of a GenAI platform

Weeks 9-11 built the pieces: retrieval, tools, evaluation, guardrails. This lesson assembles them into
the shape a production system actually takes, and — just as important — the **order** in which to add
each piece.

Chip Huyen's "Building A Generative AI Platform" is the map. Her sequence matters because each step is
justified by a problem the previous one exposes.

## The build order

```text
                 ┌──────────── observability across everything ────────────┐
   user request  │                                                          │
        │        ▼                                                          │
        ├─▶ input guardrail ─▶ context construction ─▶ router/gateway ─▶ model
        │                            (RAG, tools)         (+ cache)      │
        │                                                                ▼
        └────────── output guardrail ◀── write actions / complex logic ◀─┘
```

**Step 1: enhance context.** Start here, because the most common failure is a model answering without the
information it needed. This is week 9-10's retrieval, query rewriting and tools.

**Step 2: put in guardrails.** Input guardrails (blocking prompt attacks, stopping private data leaving
for an external API) and output guardrails (quality, safety, PII) — week 11. Note the trade-off Chip
highlights: guardrails add latency, and an output guardrail that waits for the whole response fights with
streaming.

**Step 3: add a model router and gateway.** A **router** sends different request types to different
models (cheap model for classification, strong model for drafting). A **gateway** is the single point
through which all model calls pass: it holds credentials, enforces rate limits and budgets, retries,
falls back to another provider, and gives you one place to log every call.

**Step 4: reduce latency with caches.** Three kinds, in increasing cleverness and risk:
- **Prompt cache** (provider-side): reuse of a long shared prefix — a big win when your system prompt and tools are large.
- **Exact cache**: identical request → stored response. Simple, and surprisingly effective for repeated queries (embeddings too). Don't cache answers that depend on the user ("where is my order?") or on the time ("what's the weather?"), or put the user in the key; give the rest an expiry date, or a changed policy keeps returning the old answer.
- **Semantic cache**: *similar* request → stored response, matched by embedding similarity. It catches rephrasings an exact cache misses, but Chip rates its value as "more dubious": it needs good embeddings, a working vector search and a threshold found by trial and error, the vector search itself costs time, and a false match returns someone else's answer. Treat the threshold as a tuned parameter with its own evaluation.

**Step 5: add complex logic and write actions.** Loops, branches, agents (week 10) and actions that
change the world. Write actions are where the guardrails and human approval from week 11 stop being
optional.

## Observability is not a step, it's a layer

Cross-cutting, and the thing that decides whether you can operate the system at all:

- **Metrics**: quality (eval pass rate, thumbs, escalations), cost per request, latency (p50/p95), token
  counts, cache hit rate, guardrail trigger rate, error and retry rates.
- **Logs**: the full rendered prompt, the response, the retrieved chunk ids, the tool calls and their
  results. "Show me the prompt" (week 9) is an operational requirement.
- **Traces**: the whole path of one request, stage by stage, with timings — so "it was slow" becomes
  "retrieval took 1.4 s of the 1.9 s".

If you log one thing, log the rendered prompt with a request id. Almost every production mystery is
solved by reading it.

## Orchestration comes last

Frameworks that wire components together (the "pipeline" layer) are genuinely useful — and Chip's advice,
like Anthropic's in week 10, is to add them **after** you understand the components, not before. A
framework chosen early dictates your architecture; chosen late, it just tidies it.

## Which layer does this requirement belong to?

| Requirement | Layer |
|---|---|
| "It should know our refund policy" | context (retrieval) |
| "It must never reveal another customer's data" | guardrail + retrieval filter (permissions) |
| "Cut the cost in half" | router (cheaper model) + cache |
| "It's too slow for chat" | streaming + cache + smaller model; measure first |
| "It should be able to issue refunds" | write action + approval |
| "We can't tell why it answered that" | observability |

Answering this question correctly is most of the architecture work. The wrong answer ("it should know our
refund policy" → fine-tune) costs weeks.

## Summary

- Build in order: context → guardrails → router/gateway → cache → complex logic and write actions.
- A gateway centralises credentials, limits, retries, fallbacks and logging; a router matches each request to a suitable model.
- Caches: prompt (shared prefix), exact (identical request), semantic (similar request, riskiest, needs its own threshold evaluation).
- Observability is a layer, not a step: metrics, full prompt/response logs with request ids, and stage-level traces.
- Add orchestration frameworks after the components are understood, not before.

**Read next:** Chip Huyen's "Building A Generative AI Platform"; the FSDL deployment lecture for the general shape (its tooling is dated).
