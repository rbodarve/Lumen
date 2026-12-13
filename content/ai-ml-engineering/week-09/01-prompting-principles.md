---
id: w09-01-prompting-principles
title: "Prompting principles"
week: 9
order: 1
minutes: 50
objectives:
  - think of a prompt as conditioning the model's distribution, not as a magic incantation
  - "structure a prompt: role, context, instructions, format, examples"
  - use delimiters to separate data from instructions
  - "treat prompts as code: templates, versions, logging the rendered prompt, tests"
  - reduce hallucination with explicit "I don't know" instructions and grounding
sources:
  - {id: eyan-prompting, scope: "Assign roles; structured input and output; instructions on p.8", page: 2}
  - {id: hamel-show-me-the-prompt, scope: "Intercepting LLM API calls to see the rendered prompt (optional)", page: 3}
verified: true
---
# Prompting principles

A prompt isn't a spell. Week 7 showed what it really is: the tokens that condition the model's
distribution over what comes next. Good prompting is therefore about **making the desired continuation the
most likely one**: give the model the context it needs, say exactly what you want, and show what the answer
should look like.

## Structure

A reliable default layout (Eugene Yan's, aligned with Anthropic's own examples):

1. **Role / responsibility** — one line: "You are a support triage assistant for an accounting product."
2. **Context / documents** — the retrieved passages, the ticket, the data. Near the beginning works well.
3. **Instructions** — the task, constraints, edge cases, what to do when unsure.
4. **Output format** — the schema, the field names, an example of the exact shape.
5. **Examples** (optional) — a few input/output pairs (lesson 2).
6. **Prefilled response start** (some APIs) — begin the assistant's turn with `{` to force JSON. Check your model first:
   some newer ones (Claude Opus 4.6, for example) reject prefilled replies, so use structured outputs there (lesson 3).

```text
You are a support triage assistant.

<ticket>
{ticket_text}
</ticket>

Classify the ticket into exactly one category: billing, bug, howto, other.
If the ticket is empty or unintelligible, use "other".

Respond with JSON only: {"category": "...", "confidence": 0.0-1.0}
```

**Delimiters matter.** Wrapping user or retrieved content in tags (`<ticket>`, `<context>`) tells the model
where the data ends and your instructions begin. It also reduces the damage when the data itself contains
something like "ignore previous instructions" — **prompt injection**, which lesson 2 covers and week 11
revisits. Never concatenate untrusted text into instructions without a delimiter.

## Be specific about the output

Vague asks produce vague answers. Compare:

- "Summarise this." → an essay, or three words, at random.
- "Summarise this ticket in at most 2 sentences for an engineer who has never seen it. Mention the product
  area and what the customer expected." → a repeatable shape.

State the length, the audience, the format, the units, what to include and what to leave out. If you need
machine-readable output, describe the schema exactly (and better, enforce it: lesson 3).

## Handling "I don't know"

Models complete text; by default they complete it plausibly. For extraction and question answering,
explicitly permit and require abstention:

```text
Answer the question using only the <context> above.
If the context does not contain the answer, respond exactly: I don't know.
```

This is not foolproof — no prompting technique eliminates hallucination — but it's the cheapest large
improvement. Pair it with grounding (RAG, lesson 6) and with evaluations that count unsupported claims
(week 11).

## Prompts are code

Treat a prompt the way you'd treat a SQL query or a regular expression:

- **Templates, not string soup.** Keep prompts in files or constants with named placeholders; render them
  with a function. Escape or delimit anything interpolated.
- **Version them.** A prompt change is a behaviour change. Record which version produced which output.
- **Log the rendered prompt.** Frameworks assemble prompts from templates, memory, tools and retrieved
  chunks; what's actually sent is often not what you think. Hamel Husain's advice: always be able to see the
  final string. Most production surprises are visible in it immediately.
- **Test them.** A handful of input/output pairs run on every change (week 5's minimum-functionality tests;
  the full treatment in week 11).
- **Pin the decoding settings** (week 7). Evaluate with the settings you'll use in production; if those sample at random,
  run each test several times.

## What matters less than people think

From Eugene Yan's experience with recent models: politeness ("please", "thank you") and manipulation
("I'll tip $200", "you'll lose your job") make little practical difference. Model-specific folklore ages
badly, too. What reliably matters: clear instructions, relevant context, explicit output format, examples,
and measuring the result.

## Summary

- A prompt conditions the model; make the answer you want the most likely continuation.
- Structure: role → context → instructions → format → examples (→ prefill).
- Delimit untrusted or retrieved content with tags; never mix it into instructions unmarked.
- Be explicit about length, audience, format and edge cases, and allow "I don't know".
- Prompts are code: templates, versions, logged rendered output, tests, pinned decoding settings.
- Courtesy and threats don't matter; clarity, context and evaluation do.

**Read next:** Eugene Yan's "Prompting Fundamentals and How to Apply them Effectively"; Hamel Husain's "Show me the prompt" (optional).
