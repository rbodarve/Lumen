---
id: w11-05-hallucination
title: "Hallucination and faithfulness"
week: 11
order: 5
minutes: 50
objectives:
  - distinguish faithfulness to the provided sources from factuality about the world
  - explain why models hallucinate, including what fine-tuning on unfamiliar facts does
  - measure faithfulness by decomposing an answer into checkable claims
  - use sampling-based consistency checks to flag likely hallucinations
  - combine the mitigations that actually work, and drop the ones that don't
sources:
  - {id: lilog-hallucination, scope: "Fine-tuning new knowledge; hallucination detection on p.3", page: 2}
  - {id: eyan-abstractive, scope: "Context-based (reference-free) faithfulness metrics (optional)", page: 4}
verified: true
---
# Hallucination and faithfulness

A model produces fluent text whether or not it has grounds for it. Two different failures hide under one
word:

- **Unfaithfulness (in-context)**: the answer contradicts or invents beyond the sources *you supplied*.
  This is measurable, because you have the sources.
- **Factual error (extrinsic)**: the answer contradicts the world. Harder to measure without an
  authority to check against.

In a RAG product, faithfulness is usually the one you can control and should measure first.

## Why it happens

- **The objective.** Next-token prediction rewards plausible continuations, not true ones. A confident
  wrong answer and a confident right answer look the same to the loss.
- **Pre-training data** contains errors, outdated facts and fiction, and the model has no way to mark
  which is which.
- **Fine-tuning on unfamiliar knowledge makes it worse.** Gekhman et al. (2024), as summarised in
  Lilian Weng's post, found that models learn fine-tuning examples containing *new* knowledge more slowly
  than examples consistent with what they already know — and once those new-knowledge examples are
  learned, they **increase the model's tendency to hallucinate**. Teaching a model to state facts it
  doesn't have teaches it to guess confidently.
- **Sampling.** Higher temperature samples less-likely tokens; specifics (numbers, names, dates) are
  where that shows up first.
- **Missing context.** If retrieval fails and the prompt doesn't permit "I don't know", the model has
  been handed a request to invent something (weeks 9-10).

## Measuring faithfulness

The workable recipe is **decompose, then check**:

1. Split the answer into **atomic claims** (roughly, one factual assertion per sentence or clause).
2. For each claim, ask: is it supported by the retrieved sources?
3. **Faithfulness** = supported claims / total claims. Report the unsupported ones; they're the bug list.

The checking step can be a natural-language-inference model, a judge (lesson 4, given the sources), or —
in this offline course — a crude lexical overlap. Crude works surprisingly well as a *screen*: it flags
the sentences worth a human's attention. Check numbers separately: a claim with a figure that appears in no source is suspect,
however many of its other words match.

Two related measures worth tracking:

- **Citation accuracy**: does each cited source actually contain the claim attributed to it? Models
  cite plausibly and wrongly.
- **Abstention behaviour**: when the sources don't contain the answer, does the system say so? Measure it
  as precision and recall over cases you've labelled "answerable" and "unanswerable".

## Sampling-based detection

For claims you can't check against sources, consistency is a useful proxy. **SelfCheckGPT** (Manakul
et al. 2023) samples the same question several times and measures whether the samples agree: if the model
knows something, its samples converge; if it's inventing, the specifics wander between samples. The
comparison can be by NLI, by embedding similarity, or simply by asking a model whether two samples agree.

It needs no external knowledge base, which is its appeal, and it costs *n* generations per check, which is
its price. Use it on the claims that matter (numbers, names, dates), not everything.

## Mitigations, ranked

1. **Ground it.** Retrieval with the sources in the prompt, and an instruction to use only those
   (week 9). This is the big one.
2. **Allow abstention explicitly.** "If the sources don't contain the answer, say: I don't know."
3. **Require citations and validate them** (week 9's validation loop). A claim that can't be traced to a
   source number fails the check and triggers a retry.
4. **Lower the temperature** for factual tasks; pin it (week 7).
5. **Verify separately.** A second pass — a judge, an NLI check, a tool that recomputes the number —
   catches what generation missed.
6. **Restructure the task.** If the answer needs a figure from a database, have the model call the
   database (week 10) rather than recall the figure.

What doesn't reliably work: telling the model "do not hallucinate" without grounding; asking "are you
sure?" and trusting the self-assessment; and assuming a bigger model has fixed it.

## Summary

- Separate faithfulness (contradicts your sources, measurable) from factuality (contradicts the world).
- Causes: the training objective, noisy pre-training data, fine-tuning on unfamiliar facts (which *increases* hallucination), sampling, and missing context.
- Measure by decomposing into atomic claims and checking each against the sources; track citation accuracy and abstention.
- Sampling-based consistency (SelfCheckGPT) flags invention without an external knowledge base, at n× the cost.
- Mitigate with grounding, permitted abstention, validated citations, low temperature, a verification pass and task restructuring.

**Read next:** Lilian Weng's "Extrinsic Hallucinations in LLMs", sections on causes and detection.
