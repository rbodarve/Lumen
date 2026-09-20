---
id: w11-03-levels-of-evaluation
title: "Three levels of evaluation"
week: 11
order: 3
minutes: 50
objectives:
  - place each requirement at the right evaluation level
  - write cheap deterministic assertions that catch most regressions
  - order the levels so expensive checks run on the fewest cases
  - distinguish offline evaluation from online signals
  - keep an evaluation set honest over time
sources:
  - {id: eyan-evals, scope: "Whole post: evaluation methods and when each applies", page: 1}
  - {id: mllm-inspect-evals, scope: "Building eval harnesses; Inspect's structure (runs with local models)", page: 1}
verified: false
---
# Three levels of evaluation

Not every requirement needs the same machinery. "The output must be valid JSON" is a two-line assertion.
"The answer must be faithful to the sources" needs judgement. Sorting requirements into **levels** is how
evaluation stays fast and affordable.

## The pyramid

```text
        human review          expensive, the ground truth, a small sample
      ────────────────
      LLM-as-judge            scales judgement, needs calibrating (lesson 4)
    ────────────────────
    assertions / unit tests   free, deterministic, run on every change
```

Wide base, narrow top. Most of your checks should be assertions; the judge handles what assertions can't
express; humans look at a sample and keep the other two honest.

## Level 1: assertions

Anything mechanically checkable belongs here:

| Check | Example |
|---|---|
| format | parses as JSON; matches the Pydantic schema (week 9) |
| content | contains the expected figure; cites a source number that exists |
| prohibitions | no PII, no promise of a refund, no `TODO` |
| shape | under N words; exactly one question; correct language |
| behaviour | abstains when the context is empty; calls the right tool |
| cost | under N tokens; under N seconds |

They're free, instant, and they never disagree with themselves. A large share of real regressions —
malformed output, missing citation, runaway length, forgotten abstention — are caught here. This is also
where the week-5 idea of **minimum functionality tests** lives: a handful of obvious cases that must
always pass.

## Level 2: LLM-as-judge

For qualities you can't express as a string check: is the answer faithful to the sources, does it answer
the question asked, is the tone right, is the summary complete? A model grades the output against
criteria you define.

The catch, and the whole of lesson 4: **a judge is itself a model that must be evaluated**. An uncalibrated
judge produces confident numbers that don't track human judgement, which is worse than no number at all.

## Level 3: human review

The ground truth. Expensive, slow, and irreplaceable:

- to **calibrate** the judge (lesson 4),
- to find failure modes nobody thought to check (error analysis, lesson 2),
- to make the final call before a risky launch.

Sample deliberately (features, scenarios, personas) rather than reviewing whatever's on top of the log.

## Order them by cost

Run the cheap levels first and only send survivors to the expensive ones:

```python
def evaluate(case, output, judge):
    passed, reasons = assertions(case, output)
    if not passed:
        return {"level": "assertion", "passed": False, "reasons": reasons}   # no judge call needed
    verdict = judge(case, output)                                            # only for cases that got this far
    return {"level": "judge", "passed": verdict["passed"], "reasons": [verdict["critique"]]}
```

On a set where a third of cases fail an assertion, that's a third fewer judge calls, and the failures you
get back are more precise ("missing citation" beats "the answer was unsatisfactory").

## Offline evaluation and online signals

**Offline** is everything above: a fixed set, run on demand, comparable across versions. It's how you
develop.

**Online** is what real usage tells you, and it's the only source of truth about whether the product
works:

- explicit: thumbs up/down, ratings, reported problems
- implicit: did the user rephrase and try again, edit the output, escalate to a human, or abandon?
- outcome: was the ticket actually resolved, the code merged, the form submitted?

Implicit signals are the most honest and the most work to instrument. Feed every online failure back into
the offline set as a case (lesson 1), which is what keeps offline evaluation from drifting away from
reality.

## Keeping the set honest

- **Don't tune on everything.** Keep a held-out slice you look at rarely; iterating against every case
  overfits your prompt to them (week 5's lesson, applied to prompts).
- **Never put eval cases in the prompt** as examples. That's leakage, and the scores will look great.
- **Re-check labels** occasionally. Requirements change; a case that encodes last quarter's rule becomes
  a test that punishes correct behaviour.
- **Version the set** alongside the code, so a score always refers to a known set of cases.

## Summary

- Three levels: assertions (free, deterministic), LLM-judge (scales judgement, must be calibrated), human review (ground truth, sampled).
- Put anything mechanically checkable in assertions: format, content, prohibitions, shape, behaviour, cost.
- Run cheap checks first; only send survivors to the judge.
- Offline evaluation is how you develop; online signals (explicit, implicit, outcome) tell you whether it really works — feed failures back as cases.
- Keep a held-out slice, never use eval cases as prompt examples, re-check labels, version the set.

**Read next:** Eugene Yan's evals post; the Mastering LLMs talk on Inspect (an eval harness that runs against local models).
