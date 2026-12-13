---
id: w12-05-deployment-monitoring
title: "Deployment and monitoring"
week: 12
order: 5
minutes: 50
objectives:
  - ship a change safely with shadow, canary and staged rollout
  - choose what to monitor, from raw inputs up to outcomes
  - name the kinds of distribution shift and how to detect them
  - recognise a degenerate feedback loop before it entrenches
  - write a rollback and incident plan before you need one
sources:
  - {id: chip-distribution-shifts, scope: "Degenerate feedback loops: detecting and correcting", page: 8}
  - {id: chip-distribution-shifts, scope: "Data distribution shifts; covariate, label, concept drift", page: 11}
  - {id: chip-distribution-shifts, scope: "Detecting shifts: statistical methods and time scale windows", page: 17}
  - {id: chip-distribution-shifts, scope: "Monitoring and observability: what to track", page: 23}
  - {id: fsdl-l5-deployment, scope: "Build a prototype; separate your model from your UI; model-as-service (2022, principles only)", page: 2}
  - {id: chip-pitfalls, scope: "Common pitfalls when building with LLMs", page: 1}
verified: true
---
# Deployment and monitoring

An LLM feature that works in your notebook is perhaps a quarter of the job. This lesson is the rest:
getting it in front of users without breaking anything, and knowing when it starts to fail.

## Ship it gradually

| Pattern | What it is | Use for |
|---|---|---|
| **Shadow** | run the new version alongside the old on real traffic, log both, **serve the old one** | risky changes; collecting comparison data with zero user risk |
| **Canary** | send a small slice of traffic (1-5%) to the new version, watch metrics, then widen | almost every change |
| **A/B** | split traffic deliberately and compare outcome metrics with statistics | changes whose value is a product question, not a correctness one |
| **Staged rollout** | internal → beta users → everyone | anything user-visible |

Shadow mode is underused and perfect for LLM work: you get real inputs and both outputs, so you can run
your eval set *and* diff the two systems on live traffic before anyone is exposed.

Whatever you use, decide **in advance**: which metric decides success, how long you watch, and what
triggers a rollback. FSDL's sequence is the same idea earlier in the lifecycle: build a prototype to
interact with, then separate the model from the UI, then make it a service.

## What to monitor

Work from the outside in; the deeper layers explain the shallower ones:

1. **Outcomes**: was the ticket resolved, the answer accepted, the draft sent? The truest signal and the
   hardest to instrument.
2. **User behaviour**: thumbs, rephrasing, edits, escalations, abandonment (week 11's online signals).
3. **Quality proxies**: eval pass rate on a sample of live traffic, judge scores, citation-validation
   failures, abstention rate.
4. **System metrics**: latency percentiles, cost per request, error and retry rates, cache hit rate,
   guardrail trigger rate, token counts.
5. **Inputs**: the distribution of what users are asking — length, language, topic mix, novel phrasings.

That last one is where a change in your users' questions shows up first, and it's the layer teams skip. It can't show
everything: when the questions stay the same and the right *answer* changes, the inputs look normal.

## Distribution shift

Chip Huyen's taxonomy, applied to an LLM product:

- **Covariate shift**: the inputs change while the right answers don't — a new customer segment asking
  in different words, a new product generating unfamiliar questions.
- **Label shift**: the distribution of correct outputs changes — suddenly most tickets are billing.
- **Concept drift**: the same input should now get a *different* answer — the refund window changed from
  30 days to 14. Your retrieval corpus is stale and every "correct" answer is now wrong.

Detection: track input statistics over **time windows** (day, week, month) and compare against a
reference period; alert on large divergence. Statistical tests help, but for LLM products the cheapest
effective monitor is often "what fraction of queries retrieve nothing above the score threshold?" —
which rises sharply when people start asking about something you don't have.

Neither monitor sees concept drift: people ask the same question, and retrieval still finds the (outdated) document.
Only fresh labels, user corrections and outcomes reveal it. That's why it bites LLM systems hardest, and its fix is unglamorous: keep the corpus
fresh, timestamp documents, and add "is this still true?" to the review loop.

## Degenerate feedback loops

A system's outputs influence the inputs it later learns from. Recommend an item → it gets clicked →
it looks popular → recommend it more. In an LLM product: the assistant's suggested phrasing becomes the
phrasing users type; its answers get pasted into the docs you later retrieve from.

**Detect**: measure how much of your traffic (or your corpus) originates from your own outputs; watch
diversity of retrieved documents over time; look for popularity concentrating.
**Correct**: keep a holdout of un-influenced traffic, inject randomisation, mark machine-generated
content in your corpus so retrieval and future training can exclude or discount it.

## Before you launch

- A **rollback** that one person can trigger in a minute, tested at least once.
- **Alerts** on the two or three metrics that actually mean "users are being harmed": error rate, p95
  latency, quality-proxy drop. More alerts than that get ignored.
- A **kill switch** for tool actions specifically: the ability to make the system read-only without a
  deploy.
- **Logs with request ids** (lesson 1) so an incident can be reconstructed, and a documented retention
  period for them.
- An **on-call answer** to "who looks at this when it breaks?" — even if it's you, write it down.

## Summary

- Roll out with shadow (log both, serve old), canary (small slice), A/B (product questions), staged; decide the success metric and rollback trigger in advance.
- Monitor outcomes → behaviour → quality proxies → system metrics → input distribution; the input layer reveals covariate shift first, but not concept drift.
- Shift types: covariate (inputs change), label (output mix changes), concept (the correct answer changes — the corpus-freshness problem).
- Degenerate feedback loops form when your outputs become your inputs; keep un-influenced holdouts and mark machine-generated content.
- Before launch: tested rollback, few meaningful alerts, a read-only kill switch for tools, logs with request ids, and a named owner.

**Read next:** Chip Huyen on monitoring and distribution shifts; the FSDL deployment lecture for the service-shape progression; Chip's pitfalls post.
