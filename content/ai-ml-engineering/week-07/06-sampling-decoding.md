---
id: w07-06-sampling-decoding
title: "Sampling and decoding"
week: 7
order: 6
minutes: 50
objectives:
  - explain how a probability distribution becomes the next token
  - use temperature, top-k and top-p, and say what each one changes
  - choose settings for factual tasks versus creative ones
  - describe stopping conditions, beam search and structured-output constraints
  - connect decoding settings to reproducibility and evaluation
sources:
  - {id: chip-sampling, scope: "Temperature, top-k, top-p, stopping condition", page: 2}
  - {id: chip-sampling, scope: "Structured outputs and constraint sampling", page: 9}
verified: true
---
# Sampling and decoding

The model gives you a probability distribution over the whole vocabulary at every step. **Decoding** is the
policy that turns those distributions into text. It's the cheapest knob you have on an LLM's behaviour:
no retraining, no prompt changes, just how you pick tokens. Most APIs expose at least some of these settings (some reasoning models fix them),
and knowing what they do prevents a lot of mysterious output.

Throughout, take one step's logits $[3, 2, 1, 0.5, 0, -1]$ over six tokens. Softmax gives

$$[0.605,\; 0.222,\; 0.082,\; 0.050,\; 0.030,\; 0.011]$$

## Greedy vs sampling

**Greedy decoding** always takes the highest-probability token (here, token 0). It's deterministic and
repeatable, and it's what `temperature=0` means in an API. It's also prone to bland, repetitive text
("the best way to do this is to do this is to do this"), because it never takes the interesting branch.

**Sampling** draws from the distribution, so token 1 would be chosen about 22% of the time. Output varies
run to run, which is what you want for writing, brainstorming and dialogue, and what you don't want
for extraction, classification or anything you plan to test.

## Temperature

Temperature $T$ divides the logits before the softmax (week 4's softmax lesson):

| $T$ | Resulting distribution | Effect |
|---|---|---|
| 0.5 | [0.860, 0.116, 0.016, 0.006, 0.002, 0.000] | sharper: nearly always the top token |
| 1.0 | [0.605, 0.222, 0.082, 0.050, 0.030, 0.011] | the model's own distribution |
| 1.5 | [0.461, 0.237, 0.121, 0.087, 0.062, 0.032] | flatter: rare tokens get a real chance |

As $T \to 0$ it becomes greedy; above about 1.5 text usually degrades into incoherence, because the tail
of nonsense tokens accumulates enough probability to be picked.

## Top-k and top-p

Temperature alone never rules anything out: with 100,000 tokens, the combined tail can still be sampled.
Two filters fix that, applied **before** sampling:

**Top-k** keeps the $k$ most likely tokens and renormalises. With $k = 2$ on the example, the
distribution becomes $[0.731, 0.269, 0, 0, 0, 0]$. Its weakness is that $k$ is fixed: when the model is
certain, 40 candidates include junk; when it's unsure, 40 may cut off good options.

**Top-p (nucleus)** keeps the smallest set of top tokens whose probabilities sum to at least $p$, then
renormalises. On the example, $p = 0.9$ keeps three tokens ($0.605 + 0.222 + 0.082 = 0.909$), giving
$[0.665, 0.245, 0.090, 0, 0, 0]$, while $p = 0.5$ keeps only the first. The size adapts to the model's
confidence, which is why top-p is the usual default. You can combine the filters with
temperature. The order differs between libraries and changes the result; this course applies temperature first, then top-k, then top-p.

**Repetition penalties** lower the logits of tokens that already appeared, to counter loops. A common version divides positive logits by
the penalty and multiplies negative ones by it (dividing a negative logit would raise it); others subtract an amount that grows with the count. They're blunt: a high penalty degrades text that legitimately repeats words, such as code.

## Stopping

Generation stops at whichever comes first: the end-of-sequence token, a **stop sequence** you supply
(e.g. `"\n\n"` or `"</answer>"`), or the maximum token limit. Chip Huyen's post highlights the practical
failure: too short a limit truncates the answer mid-sentence, and you pay for the tokens anyway. For
structured output, a truncated JSON is invalid JSON, so leave headroom and check for truncation
(APIs report a finish reason such as "length").

## Beyond sampling one token at a time

- **Beam search** keeps the $b$ most likely *sequences* and extends them all, then returns the best. It
  suits translation and short, constrained outputs, and is rarely used for chat: it produces safe, dull text
  and costs $b\times$ the compute.
- **Structured outputs / constrained decoding.** If the answer must be valid JSON matching a schema, mask
  out every token that would break the grammar before sampling. Then invalid output is impossible rather
  than merely unlikely. That's how the "JSON mode" and structured-output features work; you'll use them in
  week 9 with Instructor.
- **Test-time compute.** Sample several answers and pick the best (by majority vote, a scoring model, or
  self-consistency). It buys accuracy with tokens. Reasoning models (week 8) also spend extra tokens,
  but in a different way: they're trained to write one long chain of thought before answering.

## What to use when

| Task | Settings |
|---|---|
| extraction, classification, code, anything you evaluate | temperature 0 (greedy); deterministic and testable |
| factual Q&A, summarisation | temperature 0-0.3, top-p 0.9 |
| brainstorming, fiction, varied suggestions | temperature 0.7-1.0, top-p 0.95 |
| several candidates to choose among | sample $n$ at higher temperature, then rank them |

Two engineering points worth remembering:

1. **Evaluation needs pinned settings.** If temperature changes between runs, you can't tell whether a
   change in output came from your prompt edit or from luck (week 5's "compare across seeds", again).
2. **Even temperature 0 isn't perfectly deterministic** from a hosted API: batching, hardware and
   floating-point nondeterminism, plus silent model updates, can change the output. Pin the model version,
   and evaluate on enough examples that small differences don't fool you.

## Summary

- Decoding turns per-step distributions into text: greedy (deterministic) or sampling (varied).
- Temperature scales logits: lower is sharper, higher is flatter; $T \to 0$ is greedy.
- Top-k keeps a fixed number of candidates; top-p keeps the smallest set summing to $p$, adapting to confidence.
- Stop conditions: EOS, stop sequences, token limit; truncation breaks structured output.
- Beam search for short constrained tasks; constrained decoding guarantees valid JSON; sampling several answers trades tokens for accuracy.
- Pin decoding settings (and the model version) whenever you evaluate.

**Read next:** Chip Huyen's "Generation configurations: temperature, top-k, top-p, and test time compute".
