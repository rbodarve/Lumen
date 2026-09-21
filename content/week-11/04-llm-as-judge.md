---
id: w11-04-llm-as-judge
title: "LLM-as-judge"
week: 11
order: 4
minutes: 55
objectives:
  - build a judge by imitating a domain expert's pass/fail judgements and critiques
  - measure judge quality with true positive and true negative rates, not raw agreement
  - write a judge prompt that criticises before it verdicts
  - recognise position, verbosity and self-preference bias
  - decide when a judge is the wrong tool
sources:
  - {id: hamel-llm-judge, scope: "The whole critique-shadowing process, steps 1-7; agreement, TPR and TNR", page: 1}
  - {id: eyan-llm-evaluators, scope: "Key considerations before adopting an LLM-evaluator; prompting techniques on p.12 (optional)", page: 2}
verified: false
---
# LLM-as-judge

Some qualities can't be asserted: is this answer faithful, complete, appropriately cautious, actually
responsive to the question? A **judge** is a model that grades outputs against criteria you define, so
that judgement scales past what a person can read.

The danger is obvious once stated: you're evaluating a model **with** a model. An uncalibrated judge
produces confident numbers that don't track reality, and you'll optimise against them for weeks.

## Critique shadowing

Hamel Husain's process, condensed. The name says the idea: the judge learns to shadow a specific human's
critiques.

1. **Find a principal domain expert.** One person whose judgement is the standard — a "benevolent
   dictator". Not a committee: you need a consistent target to imitate.
2. **Build a diverse dataset.** Cover features × scenarios × personas (lesson 2). Synthetic inputs are
   fine for coverage as long as a human checks that they're realistic.
3. **Have the expert judge: binary pass/fail plus a written critique.** The critique is the valuable
   part; it makes the implicit criteria explicit, and it becomes the material for the judge prompt.
4. **Fix the errors you find.** Many failures at this stage are plain bugs, and fixing them is worth more
   than any judge.
5. **Build the judge iteratively.** Start from the expert's own examples and critiques as few-shot
   material. Run it, compare with the expert on fresh examples, look at disagreements, refine the prompt.
   Repeat until the two converge.
6. **Measure agreement properly** (below), on data the judge prompt wasn't tuned on.
7. **Error-analyse the judge itself**, and split it into specialised judges if one prompt is trying to
   check too many things.

## Measuring the judge

Treat the expert's labels as ground truth and the judge as a classifier (week 5):

- **True positive rate (recall on failures)**: of the outputs the expert failed, what share does the judge fail?
- **True negative rate**: of the outputs the expert passed, what share does the judge pass?

**Report both separately.** Raw agreement is misleading whenever the classes are imbalanced: on a set
where 90% of outputs are fine, a judge that passes everything scores 90% agreement and catches nothing.
Hamel's guide makes exactly this point, noting that raw agreement was usable in his example only because
the data was roughly balanced.

A judge with a good TNR but a poor TPR is a rubber stamp. A judge with a good TPR and poor TNR cries
wolf and will train you to ignore it. Track both across judge-prompt revisions; that's your convergence
signal.

## Writing the judge prompt

- **Binary verdict**, as in the expert's labels. Likert 1-5 scales sound richer and are mostly noise:
  different runs disagree about what "4" means, and you can't act on the difference.
- **Critique first, verdict last.** Reasoning before the answer (week 9) applies to judges too, and the
  critique is what you read when you disagree with the verdict.
- **Give the criteria explicitly**, in the expert's words, with their examples. "Is this good?" is not a
  criterion.
- **One judge, one question.** Faithfulness and tone are two judges, not one prompt with two scores.
- **Show the context the expert had**: the question, the retrieved sources, the answer. A judge can't
  check faithfulness without the sources.

A workable shape:

```text
You are evaluating whether an answer is faithful to the provided sources.
Faithful means: every factual claim in the answer is supported by the sources. Extra caveats are fine.
Unsupported specifics (numbers, dates, names) are not.

<sources>...</sources>
<question>...</question>
<answer>...</answer>

First write a short critique quoting the specific claim you checked.
Then write exactly one line: VERDICT: pass   or   VERDICT: fail
```

Parse the last line; if it isn't there, treat it as an error and retry (week 9's validation loop), rather
than guessing.

## The biases to check for

- **Position bias**: in pairwise comparisons, judges favour one position. Run each pair **both ways** and
  count how often the verdict flips; that flip rate is a direct measure of the bias.
- **Verbosity bias**: longer answers score better regardless of quality. Check whether your judge's pass
  rate correlates with length.
- **Self-preference**: models tend to prefer their own style of output. Using a different model family as
  judge than as generator is a cheap mitigation.
- **Leniency drift**: a judge whose prompt was tuned on one system quietly becomes wrong for the next.
  Re-validate against the expert whenever the judge model or the system changes materially.

## When not to use a judge

- When an assertion will do (lesson 3). Never pay a model call to check for valid JSON.
- When the criterion is genuinely subjective and you haven't decided what you want. The judge can't
  resolve what the expert hasn't articulated.
- When you can't give the judge the evidence (no sources, no ground truth): it will confidently guess.
- For final launch decisions on high-stakes behaviour: sample and look yourself.

## Summary

- A judge scales one expert's judgement; build it by imitating their pass/fail labels and critiques.
- Process: expert → diverse dataset → binary labels + critiques → fix obvious bugs → iterate the judge prompt to convergence → measure → error-analyse the judge.
- Measure TPR and TNR separately against expert labels; raw agreement hides failure on imbalanced data.
- Prompt: binary verdict, critique first, explicit criteria, one question per judge, full context.
- Watch position, verbosity and self-preference bias; re-validate when anything changes.
- Don't use a judge where an assertion works, where the criterion is undecided, or where there's no evidence to judge against.

**Read next:** Hamel Husain's complete LLM-as-judge guide; optionally Eugene Yan on LLM evaluators.
