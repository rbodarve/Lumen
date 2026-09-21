---
id: w10-03-workflows-and-agents
title: "Workflows and agents"
week: 10
order: 3
minutes: 50
objectives:
  - distinguish a workflow (code-defined path) from an agent (model-directed process)
  - recognise the five workflow patterns and pick one for a given task
  - describe the agent loop, its stopping conditions and its human checkpoints
  - estimate how reliability compounds across steps
  - decide when the simplest option really is a single well-built LLM call
sources:
  - {id: anthropic-building-effective-agents, scope: "What are agents; when (and when not) to use them; frameworks; the five workflow patterns; agents", page: 2}
  - {id: chip-agents, scope: "Planning overview; foundation models as planners on p.10", page: 7}
verified: false
---
# Workflows and agents

"Agent" is used for everything from a prompt chain to an autonomous system. The useful distinction,
and the one Anthropic's engineering post draws:

- **Workflow**: LLM calls and tools orchestrated through **paths you define in code**.
- **Agent**: the **model decides** what to do next, which tools to use and when it's finished, in a loop.

Both are built from the same building block: the **augmented LLM**, a model with retrieval, tools and
memory (lessons 1, 2 and 5).

## Start simpler than you think

The strongest advice in that post is about restraint: find the simplest solution and add complexity only
when it's needed. **For many applications, a single LLM call with good retrieval and a few in-context
examples is enough.** Agentic systems trade latency and cost for task performance, and that trade only
pays off sometimes.

The same goes for frameworks. They hide the prompts and responses behind abstraction layers, which makes
debugging harder and makes complexity tempting. Start with the API directly; you've already written the
whole tool loop (lesson 2) in about fifteen lines. If you do adopt a framework, understand the code
underneath it.

## The five workflow patterns

| Pattern | Shape | Use when |
|---|---|---|
| **Prompt chaining** | step 1 → (gate) → step 2 → step 3 | the task splits into fixed sequential subtasks; accuracy matters more than latency |
| **Routing** | classify → one of several specialised handlers | inputs fall into distinct categories that need different prompts, tools or models |
| **Parallelisation** | run subtasks side by side (**sectioning**), or the same task several times (**voting**) | subtasks are independent, or several attempts raise confidence |
| **Orchestrator-workers** | a lead model splits work dynamically, workers do it, results merge | the subtasks aren't known in advance (e.g. which files to change) |
| **Evaluator-optimiser** | generate → critique → revise, loop | you have clear criteria and revision demonstrably helps |

Two notes from practice. A **gate** in a chain (a cheap check between steps: is this even a valid input?)
catches errors early and saves the expensive later steps. And an evaluator-optimiser loop only works when
the evaluator is *actually* able to tell good from bad, which is worth verifying before you trust it
(week 11).

## Agents

An agent is the loop from lesson 2, run open-endedly: the model plans, calls tools, reads the results
(**environment feedback**), and decides whether it's done. Agents suit problems where the number of steps
can't be predicted, and where you can't hard-code the path: debugging, multi-file code changes, research
across many sources.

What an agent needs to be safe and finishable:

- **Stopping conditions**: a maximum number of steps, a time budget, a token budget.
- **Environment feedback the model can act on**: test results, error messages, tool errors (lesson 2).
- **Human checkpoints**: approval before irreversible actions, and at natural milestones.
- **Observability**: log every step; an agent that fails silently in the middle is untraceable.
- **A sandbox**: restricted credentials and filesystem, because an agent will do exactly what it decides to.

## Reliability compounds

The unglamorous reason to keep pipelines short: per-step reliability multiplies. If each step succeeds
95% of the time and the steps are independent, ten steps succeed $0.95^{10} \approx 60\%$ of the time;
twenty steps, 36%. At 99% per step, ten steps give 90%.

That arithmetic explains three practices: **fewer steps**, **checks between steps** (a gate that catches a
bad intermediate result stops the error compounding), and **retries at the step level** rather than
restarting everything. It's also why "just let the agent figure it out" fails on long tasks while a
workflow with five well-tested steps succeeds.

## Choosing

```text
Can one well-built LLM call with retrieval and examples do it?      → do that
Is the path fixed and known?                                        → workflow (chain / route / parallel)
Is the decomposition unknown but the goal clear?                    → orchestrator-workers
Are there clear criteria and revision helps?                        → evaluator-optimiser
Is the number of steps unpredictable and the environment gives feedback? → agent, with limits and checkpoints
```

Cost and latency rise down that list, and so does the value of good evaluation: the more decisions you
hand to the model, the more you need to measure what it decided (week 11).

## Summary

- Workflow = paths defined in code; agent = the model decides the path. Both build on the augmented LLM.
- Try one good LLM call first; add structure only when measurement says you need it, and prefer plain API code to frameworks you can't debug.
- Patterns: prompt chaining (with gates), routing, parallelisation (sectioning/voting), orchestrator-workers, evaluator-optimiser.
- Agents need stopping conditions, environment feedback, human checkpoints, logging and a sandbox.
- Reliability multiplies: 0.95 per step is 60% over ten steps. Fewer steps, gates between them, step-level retries.

**Read next:** Anthropic's "Building effective agents" in full; Chip Huyen's agents post.
