---
id: w12-02-latency-and-cost
title: "Latency and cost"
week: 12
order: 2
minutes: 50
objectives:
  - explain why output tokens dominate latency and weigh heavily in cost
  - compute cost per request and project it to a monthly bill
  - budget latency per stage and report percentiles, not averages
  - "apply the levers in order of effect: fewer output tokens, routing, caching, streaming"
  - benchmark before optimising, and distrust aging tool comparisons
sources:
  - {id: hamel-llm-latency, scope: "Background and method: hold variables fixed and benchmark (the 2023 tool rankings are dated)", page: 2}
  - {id: chip-genai-platform, scope: "Step 4: reduce latency with cache; router and gateway", page: 17}
verified: true
---
# Latency and cost

Two numbers decide whether an LLM feature survives contact with production: how long a user waits, and
what it costs per request. Both come from the same place — tokens — so they're one lesson.

## Why output tokens dominate latency

Generation has two phases (week 7):

- **Prefill**: the prompt is processed in parallel. Long prompts are surprisingly cheap in *time*.
- **Decode**: output tokens are produced one at a time, each needing a full pass over the model.

So **latency scales with output length**, not prompt length. A 4,000-token prompt with a 50-token answer
feels fast; a 200-token prompt with an 800-token answer feels slow.

Two metrics, not one:

- **Time to first token (TTFT)**: how long until *something* appears. Dominated by prefill, queueing and
  your own pipeline (retrieval, guardrails).
- **Total time**: TTFT + output tokens × time per token.

**Streaming** doesn't make anything faster; it makes TTFT the number the user feels. That's often the
single biggest perceived-latency win available, and it's free — with one catch from lesson 1: an output
guardrail that must see the whole response before showing anything gives the streaming benefit back.

## Cost arithmetic

Providers price input and output tokens separately, output typically several times higher. A worked
example, at $3 per million input tokens and $15 per million output:

```text
1,500 input tokens  × $3/1M  = $0.0045
  400 output tokens × $15/1M = $0.0060
                     per request = $0.0105
1,000,000 requests/month      = $10,500
```

Note that the 400 output tokens cost **more than** the 1,500 input tokens: 57% of the bill. That isn't a law. At these
prices an output token costs five times an input token, so input is the bigger half once the prompt is more than five
times the answer. A RAG request with 6,000 input and 300 output tokens is 80% input ($0.018 against $0.0045), and agents
are often more extreme. Work out your own ratio before choosing a lever.

Back to the example. Suppose
prompt caching covers 90% of that input — realistic when a long system prompt and tool definitions are
shared across requests — and cached input is billed at a tenth of the normal price:

```text
  150 uncached input × $3/1M        = $0.00045
1,350 cached input   × $3/1M × 0.1  = $0.000405
  400 output         × $15/1M       = $0.0060
                       per request  = $0.006855   →  $6,855/month
```

A **34.7% saving** ($3,645 a month) for a configuration change — the number the exercise asks you to
compute. Note what the caching *can't* touch: the output tokens, still $6,000 of that bill.

Do this arithmetic *before* building. A feature that costs $0.01 per request is fine for 10,000 requests a
month and a serious business decision at 10 million.

## The levers, in order of effect

1. **Produce fewer output tokens.** Ask for shorter answers, structured output instead of prose,
   `max_tokens` limits, and no "think step by step" where it isn't needed. This hits latency and cost together.
2. **Route to a smaller model** for the easy majority of requests (lesson 1). Classification and
   extraction rarely need your strongest model.
3. **Cache**: prompt cache for shared prefixes, exact cache for repeated requests, semantic cache with care.
4. **Shorten the input** where it's genuinely large: fewer retrieved chunks, tighter system prompt,
   cleared old tool results (week 10). Mostly a cost lever, not a latency one.
5. **Parallelise** independent work (retrieval and a guardrail check can run together).
6. **Stream**, for perceived latency.

## Measure percentiles

Report **p50 and p95** (lesson 1's trace summariser), never just the mean. One request in ten taking
four seconds is what generates complaints, and an average of 1.2 s hides it entirely. p95 hides things too: it shows only
slowness that hits more than 5% of requests. With enough traffic, add **p99**.

Tail latency has specific causes worth knowing: retries after a provider error (each one adds a full
round trip), unusually long outputs, cold caches, and queueing under load. A retry policy with no cap
turns a provider hiccup into a minutes-long request.

Set a **latency budget per stage** and check it in your traces:

| Stage | Budget |
|---|---|
| input guardrail | 50 ms |
| retrieval (+ rerank) | 300 ms |
| model TTFT | 800 ms |
| output guardrail | 100 ms |

When a budget is blown, the trace tells you which stage; without budgets you get "it feels slow".

## Benchmark honestly

Hamel Husain's latency note is a good model for *method*: hold everything else fixed (same prompt, same
output length, same hardware), change one thing, measure. Its actual findings are from 2023 and the
serving landscape has changed several times since; **treat any tool ranking as expired on arrival** and
re-run the comparison on your own workload. The method survives; the leaderboard doesn't.

## Summary

- Latency scales with **output** tokens (decode is sequential); prompt length mostly costs money, not time.
- Track TTFT and total separately; streaming improves TTFT-as-experienced and conflicts with whole-response output guardrails.
- Cost = input × input price + output × output price; which half dominates depends on your token ratio (long RAG prompts: input; short prompts: output). Prompt caching cut a third in the example.
- Levers in order: fewer output tokens → routing → caching → shorter input → parallelism → streaming.
- Report p50/p95 (p99 for rarer slowness) and budget latency per stage; cap retries, since they drive the tail.
- Benchmark on your own workload; published tool comparisons age fast.

**Read next:** Chip Huyen's platform post (caching, router); Hamel Husain's latency note for the benchmarking method.
