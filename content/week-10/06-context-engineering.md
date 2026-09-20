---
id: w10-06-context-engineering
title: "Context engineering"
week: 10
order: 6
minutes: 50
objectives:
  - explain the attention budget and context rot, and why more context isn't free
  - write a system prompt at the right altitude
  - budget the context window across its components
  - compact a long conversation without losing what matters
  - choose between compaction, note-taking and sub-agents for long tasks
sources:
  - {id: anthropic-context-engineering, scope: "Why context engineering matters; the anatomy of effective context; compaction; note-taking; sub-agents", page: 1}
  - {id: breunig-contexts-fail, scope: "How long contexts fail (optional)", page: 1}
verified: false
---
# Context engineering

Prompt engineering asks "what do I write?". **Context engineering** asks the bigger question: of
everything that *could* go into this call — system prompt, tools, examples, retrieved documents, history,
memories, tool results — **what actually earns its place?**

Anthropic's formulation is the one to remember: find the **smallest set of high-signal tokens that
maximise the chance of the outcome you want**.

## Why context isn't free

Models have long context windows, and it's tempting to fill them. Two reasons not to:

**Context rot.** As the number of tokens grows, the model's ability to accurately recall information from
that context *decreases*. Every model shows this, some more gently than others. It's a performance
gradient, not a cliff: a long-context model stays capable but gets less precise at retrieval and
long-range reasoning.

**The architecture explains it.** Attention (week 7) relates every token to every other: $n$ tokens give
$n^2$ pairwise relationships, and a fixed-size model has to spread its attention across all of them.
Models also see far more short sequences than long ones in training, so they have less experience with
context-wide dependencies.

So treat context as a **finite attention budget** with diminishing returns, and spend it deliberately.

## The anatomy of a good context

**System prompt: the right altitude.** Two failure modes sit on either side. Too low: brittle
if-this-then-that logic hardcoded into the prompt, which grows and breaks. Too high: vague guidance
("be helpful, be accurate") that gives the model nothing to act on. The zone between is specific
guidance that a competent new colleague could follow.

**Tools: few, distinct, token-efficient** (lesson 2). Every tool definition sits in the context on every
call, and bloated results eat the budget. Return what's needed, not everything the API happened to send.

**Examples: curated, not exhaustive.** A handful of canonical examples beats a long list of edge cases.
People stuff prompts with every unusual case they've seen; that's what fine-tuning or a rule is for.

**Retrieval: just in time.** Rather than preloading everything that *might* be relevant, let the agent
fetch what it needs when it needs it (a search tool, a file reader). That keeps the context small and
current, at the price of extra round trips.

## Budgeting

A practical exercise for any LLM feature: write down the components and their token budgets.

| Component | Typical share | Notes |
|---|---|---|
| system prompt + tools | fixed, measured once | pay it on every call; keep it lean |
| retrieved documents | the biggest variable cost | k chunks × chunk size; the first thing to tune |
| conversation history | grows without limit | the thing compaction targets |
| memory / notes | small, capped | lesson 5 |
| room for the answer | reserve it explicitly | truncated answers are a self-inflicted wound |

Measure the real numbers with your tokenizer (week 7) rather than guessing, and log them per request:
when quality drops, the token counts usually explain it.

## Compaction

When a conversation approaches the limit, **compaction** summarises it and restarts the context with that
summary. It's the first lever for long-horizon coherence.

What Claude Code keeps and discards is a good template: preserve **architectural decisions, unresolved
bugs and implementation details**; discard **redundant tool outputs and superseded messages**; carry over
the most recently touched files.

Two pieces of advice from the post worth copying:

- **Tune the compaction prompt on real traces**, maximising *recall* first (capture everything relevant),
  then improving *precision* (cut the fluff). Over-aggressive compaction loses the subtle detail whose
  importance only shows up later.
- **The lightest-touch form is clearing old tool results.** Once a tool call is deep in the history, the
  raw result rarely needs to be there. This is nearly free and often enough on its own.

## Choosing a long-horizon strategy

| Technique | Best for |
|---|---|
| **Compaction** | conversational tasks with lots of back-and-forth |
| **Structured note-taking** | iterative work with clear milestones (lesson 5) |
| **Sub-agents** | research and analysis that benefits from parallel, isolated exploration |

They combine: an agent can take notes, compact when it gets long, and delegate deep dives to sub-agents.

## Summary

- Context engineering = choosing the smallest set of high-signal tokens for each call.
- Context rot is real: recall degrades as context grows ($n^2$ attention relationships, training skewed to short sequences).
- System prompts belong at the right altitude; tools few and lean; examples canonical; retrieval just in time.
- Budget the window across system, tools, retrieval, history, memory — and reserve room for the answer.
- Compaction keeps decisions, unresolved problems and recent state, and drops stale tool results; clearing old tool results is the cheapest version.
- Compaction, note-taking and sub-agents suit different task shapes and compose well.

**Read next:** Anthropic's "Effective context engineering for AI agents" in full; optionally Drew Breunig on how long contexts fail.
