---
id: w12-04-when-context-fails
title: "When context fails"
week: 12
order: 4
minutes: 45
objectives:
  - name the four ways a long context degrades a system
  - recognise each failure from its symptoms in production
  - match each failure to the mitigation that addresses it
  - explain why a large context window doesn't remove the problem
  - keep tool loadouts small and relevant
sources:
  - {id: breunig-contexts-fail, scope: "Context poisoning (the Gemini Pokémon goals example)", page: 2}
  - {id: breunig-contexts-fail, scope: "Context distraction: the 100k-token observation and the Databricks 32k finding", page: 3}
  - {id: breunig-contexts-fail, scope: "Context confusion: too many tools", page: 4}
  - {id: breunig-contexts-fail, scope: "Context clash", page: 6}
  - {id: lmartin-context-engineering, scope: "Write, select, compress, isolate (the mitigation families)", page: 1}
verified: false
---
# When context fails

Week 10 covered context engineering as a design discipline. This lesson is the failure catalogue: the
four specific ways long contexts break systems in production, from Drew Breunig's write-up, with the
symptoms you'll actually observe.

## 1. Context poisoning

**A hallucination or error enters the context and is then referenced again and again.**

The clearest documented example comes from the Gemini 2.5 technical report on an agent playing Pokémon:
when parts of its context (goals, summary) are poisoned with misinformation about the game state, the
model "can become fixated on achieving impossible or irrelevant goals" — and the report notes that this
"can often take a very long time to undo".

- **Symptom**: the agent pursues something that makes no sense, repeats it, and restating the truth
  doesn't fix it because the bad fact is still in the context (or in its notes and memory, week 10).
- **Mitigation**: validate before writing to memory or notes; keep a summary the agent can't silently
  edit; make it cheap to *reset* context; separate observed facts from inferred ones.

## 2. Context distraction

**The context grows so long that the model over-focuses on it and neglects what it learned in training.**

Same report, same agent: beyond roughly **100k tokens**, it "showed a tendency toward favoring repeating
actions from its vast history rather than synthesizing novel plans". And smaller models hit this far
sooner — Breunig cites a Databricks study where correctness began falling around **32k** for Llama 3.1
405B, and earlier for smaller models.

- **Symptom**: repetition. The agent redoes what it already did instead of forming a new plan.
- **Mitigation**: compaction (week 10), summarise and restart, keep the working set small. This is the
  answer to "why not just use the million-token window?": long context is for **retrieval and
  summarisation**, not for multi-step generative reasoning.

## 3. Context confusion

**Superfluous content in the context gets used, producing a worse answer.**

The canonical case is tools: attach every MCP server you own and the model has dozens of tool
definitions competing for attention. It will call one of them — often the wrong one — because it's there.
"There can be such a thing as too many tools."

- **Symptom**: irrelevant tool calls, answers drifting toward whatever extra material was in the prompt.
- **Mitigation**: **tool loadouts** — select the handful of tools relevant to this request (retrieval over
  tool descriptions, exactly like RAG), and trim retrieved chunks to what's needed. Fewer, more distinct
  tools (week 10's design rules).

## 4. Context clash

**New information or tools conflict with what's already in the context.**

Information arrives over time in a conversation; an early wrong assumption, a superseded requirement or
two tools with overlapping purposes all leave the model reconciling contradictions. Its own earlier
(wrong) reasoning is part of the context too.

- **Symptom**: hedging, inconsistency between turns, answers that mix an old requirement with a new one.
- **Mitigation**: remove superseded content rather than appending corrections; resolve contradictions on
  write (week 10's memory hygiene); prefer a clean restart with a summary when requirements change
  materially.

## The mitigation families

Lance Martin's framing groups every technique into four verbs, which map neatly onto weeks 9-12:

| Verb | What it means | Where you've seen it |
|---|---|---|
| **Write** | put information outside the context (notes, memory, files) | week 10 note-taking |
| **Select** | bring in only what's relevant (RAG, tool loadouts) | weeks 9-10 retrieval |
| **Compress** | summarise, compact, clear old tool results | week 10 compaction |
| **Isolate** | split across sub-agents or sessions with clean contexts | week 10 sub-agents |

If you can name the failure, the verb usually follows: poisoning → write (validated) and isolate;
distraction → compress; confusion → select; clash → write (resolve on write) and compress.

## Summary

- Four failure modes: **poisoning** (an error keeps being referenced), **distraction** (over-focus on a long history), **confusion** (superfluous content gets used), **clash** (contradictory content).
- Evidence: the Gemini 2.5 Pokémon agent fixating on impossible goals and repeating actions beyond ~100k tokens; correctness falling from ~32k for Llama 3.1 405B and earlier for smaller models.
- A big context window doesn't fix this: long context serves retrieval and summarisation better than multi-step reasoning.
- Too many tools is a real failure: use per-request tool loadouts.
- Mitigations group as write, select, compress, isolate.

**Read next:** Drew Breunig's "How long contexts fail"; Lance Martin's context-engineering post for the four-verb framing.
