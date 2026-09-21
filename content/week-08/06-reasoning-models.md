---
id: w08-06-reasoning-models
title: "Reasoning models and test-time compute"
week: 8
order: 6
minutes: 50
objectives:
  - explain chain-of-thought and what makes a "reasoning model" different
  - describe the four ways reasoning models are built, including RL with verifiable rewards
  - compute the gain from self-consistency voting and best-of-n
  - decide when a reasoning model is worth its cost, and when it isn't
  - recognise overthinking, unfaithful reasoning traces and the cost of thinking tokens
sources:
  - {id: raschka-reasoning-llms, scope: "Whole post: defining reasoning models, when to use them, the four ways to build them", page: 1}
  - {id: lilog-why-we-think, scope: "Computation as a resource; thinking in tokens; branching and editing on p.3", page: 2}
verified: false
---
# Reasoning models and test-time compute

Until 2024, better answers meant a bigger model. Then a second axis opened: **spend more compute at
inference time**. A model that writes out its thinking before answering solves problems that the same model
answers wrongly when it replies immediately. This lesson covers how that works and what it costs.

## From chain-of-thought to reasoning models

**Chain-of-thought (CoT)** prompting ("think step by step") was the first version: ask for intermediate
steps and accuracy on multi-step problems goes up. The mechanism is plain once you know the architecture:
each generated token is another forward pass with the previous work in context, so writing steps gives the
model both more computation and a place to keep intermediate results. There is no scratchpad other than
the text it writes.

A **reasoning model** is one *trained* to do this: it produces a long internal chain (often hidden or
collapsed in the UI, sometimes billed as "thinking tokens") before its answer, and it has learned to
backtrack, check itself and try alternatives. DeepSeek-R1, OpenAI's o-series and Claude's extended thinking
are examples. Sebastian Raschka's definition is useful: a reasoning model is one built for multi-step
problems requiring intermediate steps, not simply a model that can be prompted into steps.

## Four ways they're built

1. **Inference-time scaling.** No training change: prompt for steps, sample several answers, vote, or use a
   verifier. Cheap to try, and the baseline everything else is measured against.
2. **Pure reinforcement learning.** Reward correct *final answers* on problems that can be checked
   automatically — maths with known answers, code that must pass tests, puzzles with verifiable solutions.
   This is **RLVR** (RL with verifiable rewards): no human preference labels, no reward model to hack,
   because correctness is checked by a program. DeepSeek-R1-Zero showed long reasoning behaviour emerging
   from this alone.
3. **SFT + RL.** Warm up with supervised fine-tuning on curated reasoning traces, then RL. This is the
   standard recipe; it produces more readable, better-formatted reasoning than pure RL.
4. **Distillation.** Generate reasoning traces with a strong model and fine-tune a small one on them. It's
   the cheapest path, and it's how small open "reasoning" models are made. (Note that in LLM practice
   "distillation" usually means training on generated outputs, not the classical logit-matching kind.)

The important idea from (2): where correctness is **machine-checkable**, you can train without human
preferences at all, and the reward is much harder to hack than a learned reward model (lesson 5).

## Test-time compute, quantified

Two ways to convert extra samples into accuracy:

**Self-consistency (majority voting).** Sample $n$ answers at a non-zero temperature and take the most
common. Take the hardest case first: independent samples, correct with probability $p$, and every error
landing on the *same* wrong answer. Then the correct answer needs an outright majority, which happens with
probability $\sum_{k>n/2} \binom{n}{k}p^k(1-p)^{n-k}$:

| $p$ | $n=1$ | $n=5$ | $n=11$ | $n=21$ |
|---|---|---|---|---|
| 0.8 | 0.80 | 0.942 | 0.988 | 0.999 |
| 0.6 | 0.60 | 0.683 | 0.754 | 0.826 |
| 0.4 | 0.40 | 0.317 | 0.247 | 0.174 |

Note the last row: when all the errors agree, voting **amplifies** whatever the model tends to do, and below
50% it makes things worse.

Real problems are usually kinder than that. On a maths or coding question the wrong answers **scatter**
across many different values, so the correct answer only needs a *plurality*, not a majority. Simulate 15
samples that are correct 35% of the time, with each error landing on one of ten different wrong values:
the vote is right about **85%** of the time, while the strict-majority formula above would predict 11%.
That's why self-consistency helps on benchmarks where single-sample accuracy is well under 50%. The
table above is the pessimistic bound; the optimistic case is one dominant correct answer against scattered
noise. What breaks both is **correlated** errors: if the model misreads the question the same way every
time, no amount of sampling fixes it.

**Best-of-n with a verifier.** If you can *check* answers (tests pass, the equation balances, a schema
validates), keep any correct one: the success rate is $1 - (1-p)^n$, which is much better: 0.6 → 0.97 at
$n = 4$. Verifiability is the whole difference, which is why coding and maths benefit most.

Both cost tokens linearly. Reasoning models push the same trade-off inside one response: more thinking
tokens, higher accuracy, higher latency and price.

## When to use a reasoning model

**Worth it:** multi-step maths, algorithmic and coding problems, planning, debugging, careful analysis of
long documents, anything where you can check the answer afterwards.

**Not worth it:** simple lookups and classification, format conversion, retrieval-grounded question
answering (the work is in the retrieval, week 10), and anything latency-sensitive or high-volume. A
reasoning model can be 5-20× more expensive per request and several times slower.

**Overthinking** is real: on easy questions, long reasoning can wander into a wrong answer the model would
have got right immediately. Most APIs let you cap the thinking budget; treat that as a parameter to tune,
like temperature.

A caution from the research: the visible reasoning trace is **not** a guaranteed account of how the model
reached its answer. Traces can be unfaithful, so don't treat them as an audit trail. Evaluate the answer.

## Summary

- Writing steps gives a model more computation and an external scratchpad; reasoning models are trained to do it at length.
- Built by: inference-time scaling, pure RL on verifiable rewards, SFT + RL, or distilling traces into a smaller model.
- RLVR checks correctness with a program, so there's no reward model to hack.
- Self-consistency: take the most common of $n$ samples. It needs a plurality, so it helps below 50% accuracy when wrong answers scatter, and fails when errors agree. Best-of-$n$ with a verifier: $1 - (1-p)^n$, far stronger.
- Use reasoning models for multi-step, checkable problems; avoid for simple, latency-sensitive or retrieval-bound tasks. Watch for overthinking and unfaithful traces.

**Read next:** Sebastian Raschka's "Understanding Reasoning LLMs"; Lilian Weng's "Why We Think" (chain-of-thought and test-time compute sections).
