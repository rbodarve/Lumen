---
id: w12-06-designing-your-capstone
title: "Designing your capstone"
week: 12
order: 6
minutes: 50
objectives:
  - scope a capstone you can actually finish in the buffer week
  - "write a design doc: problem, users, evals, architecture, risks, milestones"
  - define done before you start building
  - choose an evaluation set first, as week 11 taught
  - plan what to keep learning after the course ends
sources:
  - {id: chip-genai-platform, scope: "The build order from Step 1: context -> guardrails -> routing -> caching -> complex logic", page: 2}
  - {id: hamel-field-guide, scope: "The most common mistake: skipping error analysis; the error analysis process", page: 2}
  - {id: chip-open-challenges, scope: "Open problems worth a project: hallucination, context construction, agents", page: 1}
  - {id: eyan-ml-design-docs, scope: "The Why and What of design docs; framing via Why, What, How", page: 1}
  - {id: eyan-ml-design-docs, scope: "Methodology and implementation sections; alternatives considered and rejected, and the two-stage review, on p.4", page: 2}
  - {id: eyan-how-to-keep-learning, scope: "Sustainable pace, personal projects, writing up what you learned, reading papers consistently", page: 1}
verified: true
---
# Designing your capstone

You have twelve weeks of pieces. The capstone is where they become one thing you can show someone.
This lesson produces a **design doc** — about two pages — which week 13 turns into a working project.

Write the doc before any code. Not because planning is virtuous, but because every hour of the next
week is already spoken for, and the doc is what stops you rebuilding the same retrieval loop twice.

## Scope it down, then down again

The most common capstone failure is ambition. A useful test: **can you demo it in ninety seconds, and
did it take fewer than fifteen hours to build?** If not, cut.

Cutting rules that work:

- **One user, one task.** "Answer questions about my own notes" beats "a research assistant".
- **A fixed corpus** you already have on disk. No scraping, no ingestion pipeline, no API keys.
- **One model call in the critical path** to start. Agents and multi-step workflows are week 10's
  material — add them only if the simple version measurably fails.
- **No UI beyond what you need to demo.** A CLI or a notebook is a finished project; a half-built web app
  is not.

Good capstone shapes, in rising order of effort: a retrieval-backed Q&A over a corpus you care about;
a structured-extraction pipeline with a schema and validation; a classifier-plus-judge evaluation
harness; a small local model served with quantization and a latency budget; an MCP server that exposes
a real tool you use.

## The design doc

Six sections. Keep each to a short paragraph or a list.

1. **Problem and user.** Who is it for (you counts), what do they do today, what gets better. One
   sentence you could say out loud.
2. **Evaluation.** The part everyone skips. Before building: 20–50 example inputs with what a good
   output looks like, and how you will score them (exact match, a rubric, a judge with a calibration
   set). If you can't write the eval, the problem isn't defined yet.
3. **Architecture.** A box diagram in words, following Chip's build order: enhance context first
   (retrieval, tools), add guardrails at the boundaries, then routing/caching only if you need them.
   Name the model, where it runs, and what happens when it's wrong.
4. **Data and sources.** Where the corpus comes from, its size, its licence, whether it contains
   anything private.
5. **Risks.** The two or three things most likely to sink it, and the cheapest test that would tell you
   early. "Retrieval might not find the right chunk" → test it on ten queries before building the rest.
6. **Milestones.** Half-day units with a demoable artefact each. Ordered so the riskiest thing is first.

Eugene Yan's design-doc guide (this week's reading) frames the same thing as **Why, What, How** — why the
problem is worth solving, what the system does, how it works in *methodology* (data and approach) and
*implementation* (how you build and operate it). Two of his habits are worth stealing:

- **Alternatives considered and rejected.** One line each for the approaches you didn't take, with the
  reason. "Fine-tune instead of retrieval — rejected, facts change weekly." This is often the most
  informative part of the doc, and it stops a reviewer re-proposing what you already thought through.
- **Review in two stages.** First an informal *pre-review* of a rough outline with one or two people, while the approach is
  still easy to change. Then the formal *review* of the finished doc, with estimates and diagrams. Big changes should come
  out of the first stage. Working alone? Let the outline rest for a day, then be your own pre-reviewer.

## Define done

Write the acceptance line into the doc before you start:

> Done = the eval set scores ≥ X, p95 latency < Y, it runs from a clean checkout with one command, and
> the README shows a real example.

Numbers you can lose against. A capstone with an honest "scores 72%, here's the error analysis and what
I'd fix next" is more impressive than one that claims to work and has never been measured — this is the
week 11 lesson applied to your own project.

## Plan the last day

Reserve the final half-day for the write-up, not the code. It contains: what it does, one screenshot or
transcript, the eval numbers, what you tried that didn't work, and what you'd do with another week. That
last part is what shows judgement, and it's what the open-problems reading is for — hallucination
measurement, context construction and making agents reliable are still open, so being specific about
your project's limits is honest, not weak.

## After the course

Keeping up is a habit, not a sprint. Eugene Yan's advice is worth copying directly: pick a **sustainable
pace** rather than as many projects as possible, choose a personal project that stretches you (a good one
is slightly scary), **write up** what you learned at the end of each, and **read papers consistently** —
a short literature review at the start of each project is the easiest way to build that habit. Add
Lumen's flashcard schedule to that and the course keeps paying out. The field's half-life is short, but the fundamentals you
built in weeks 3–8 — arrays, gradients, attention, tokenization — are the slow-moving part.

## Summary

- Scope to one user and one task, a fixed corpus, one model call, and a demo you can give in ninety seconds.
- The design doc: problem/user, evaluation, architecture, data, risks, milestones — evals written before code; Eugene Yan's Why/What/How framing, plus "alternatives considered and rejected" and a two-stage review (rough pre-review, then the finished doc).
- Order milestones so the riskiest assumption is tested first, in half-day units with a demoable artefact.
- Define done as numbers you can lose against; an honest score plus error analysis beats an unmeasured claim.
- Reserve the last half-day for the write-up, including what didn't work and what you'd do next.

**Read next:** Eugene Yan's "How to Write Design Docs for Machine Learning Systems" before you write yours; Chip's open challenges for project ideas and honest limits; Eugene Yan on how to keep learning; the interview questions in week 13 as a self-test.
