---
id: w11-01-why-evaluation
title: "Why evaluation comes first"
week: 11
order: 1
minutes: 45
objectives:
  - explain why "it looks good to me" stops working almost immediately
  - describe the evaluation-driven development loop
  - build a first evaluation set and run it as a harness
  - detect a regression instead of discovering it in production
  - avoid the generic-metrics trap
sources:
  - {id: hamel-your-product-needs-evals, scope: "Whole post: why evals, the iteration loop, and what teams get wrong", page: 1}
  - {id: eyan-product-evals, scope: "Whole post: evals that reflect the product, not the benchmark", page: 1}
verified: false
---
# Why evaluation comes first

Every week so far has ended with "…and measure it". This week is the measuring. It's the difference
between an AI demo and an AI product, and it's the skill that makes all the others usable: without
evaluation you can't tell whether a prompt change, a new model, a reranker or a fine-tune helped.

## Why vibes stop working

Judging outputs by reading them is fine on day one. Then:

- You change a prompt to fix one case and silently break three others.
- A model version changes under you and nobody notices for a week.
- Two people disagree about whether an answer is good, with no way to settle it.
- You can't answer "is it better than last month?" or "which of these two is better?".

The fix isn't a dashboard of generic metrics. It's a set of **examples with known-good outcomes** that you
run on every change, plus the habit of **looking at your actual data**.

## The loop

```text
      ┌─────────────────────────────────────────────┐
      ▼                                             │
  look at real outputs  →  find failure patterns  → fix one  →  re-run the eval set
      ▲                                             │
      └───────────── add every new failure as a case ┘
```

Concretely:

1. **Collect traces**: real (or realistic) inputs and the system's outputs.
2. **Look at them** one by one and write open-ended notes on what's wrong (lesson 2).
3. **Turn the patterns into cases**: an input, and what a good output must (or must not) do.
4. **Run the whole set** on every change; compare against the previous run.
5. **Add each new failure** you find in production as a new case, permanently.

Hamel Husain's framing: evaluation isn't a phase you do before launch, it's the *loop* you develop in.
The teams that ship reliable LLM products are the ones who look at their data constantly.

## What a case looks like

A case is not a benchmark score. It's small and concrete:

```python
{
  "id": "refund-window-contractor",
  "input": {"question": "and for contractors?", "history": ["What is the refund window?"]},
  "must_contain": ["30 days"],
  "must_not_contain": ["I don't know"],
  "notes": "follow-up question; failed before query rewriting was added",
}
```

Twenty of these beat any public benchmark, because they encode *your* requirements. Cases come from:
real user questions, bugs you've fixed (a regression test for each), edge cases you're nervous about,
and the boring middle of your traffic, which is easy to forget and is most of the volume.

## Don't start with generic metrics

The common failure is to reach for a library of ready-made metrics — "hallucination", "toxicity",
"coherence" — and watch numbers that don't move with anything you care about. Eugene Yan's and Hamel's
posts make the same point from different angles: too many metrics fragment attention, and generic
metrics miss the domain-specific failures that actually hurt.

Start **bottom-up**: look at data, let the failure categories emerge, then define metrics for *those*
(lesson 2). Add the generic ones later, if they earn their place.

A useful discipline is one **primary metric** (the thing you're trying to move, often just "pass rate on
the eval set") plus a few **guardrail metrics** that must not get worse: latency, cost per request,
refusal rate, and any subgroup you care about.

## The harness

The mechanics are ordinary software:

```python
def run_eval(cases, system):
    results = []
    for case in cases:
        output = system(case["input"])
        passed, reasons = check(case, output)     # assertions, a judge, or both (lesson 3)
        results.append({"id": case["id"], "passed": passed, "reasons": reasons, "output": output})
    return results
```

Then: a pass rate, a list of failures to read, and a comparison with the last run so a **regression** is
visible immediately. Pin the model version and decoding settings (week 7), or you're measuring noise.

Run it in CI if you can. A pull request that drops the pass rate from 0.92 to 0.71 should be as obvious
as a failing unit test.

## Summary

- Reading outputs by hand doesn't scale and can't detect regressions; evaluation is the development loop, not a launch gate.
- Loop: collect traces → read them → turn patterns into cases → run on every change → add new failures as cases.
- A case is a concrete input plus what the output must (and must not) do; twenty of yours beat a public benchmark.
- Start bottom-up from real failures, not from a library of generic metrics; one primary metric plus guardrails.
- The harness is ordinary code: pass rate, failures to read, and a comparison with the previous run, with settings pinned.

**Read next:** Hamel Husain's "Your AI product needs evals"; Eugene Yan on product-focused evals.
