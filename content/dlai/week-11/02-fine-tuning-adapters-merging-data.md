---
id: w11-02-fine-tuning-adapters-merging-data
title: "Fine-tuning: adapters, merging, editing and synthetic data"
week: 11
order: 2
minutes: 45
objectives:
  - count the trainable parameters of a LoRA adapter and explain its zero start
  - choose which layers to fine-tune from how the new data differs
  - merge fine-tuned models with task vectors and explain why plain averaging can fail
  - update a fact without retraining
  - make synthetic fine-tuning data that is diverse and selected, and distil a teacher
sources:
  - {id: tb-text-to-lora-generates-task-specific-lora-adapters-directly-from-natural-language-descriptions, scope: "Whole post"}
  - {id: tb-semi-sample-efficient-modality-integration-tackles-new-domains-with-few-shot-examples, scope: "Whole post"}
  - {id: tb-surgical-fine-tuning-modifies-layers-based-on-data-differences, scope: "Whole post"}
  - {id: tb-localize-and-stitch-improves-methods-for-merging-and-fine-tuning-multiple-models, scope: "Whole post"}
  - {id: tb-researchers-developed-automated-system-for-efficient-model-merging, scope: "Whole post"}
  - {id: tb-update-any-language-model, scope: "Whole post (SERAC)"}
  - {id: tb-active-inheritance-a-smarter-way-to-train-models-with-synthetic-data, scope: "Whole post"}
  - {id: tb-researchers-increasingly-fine-tune-models-on-synthetic-data-but-generated-datasets-may-not-be-sufficiently-diverse-new-work-used-agentic-workflows-to-produce-diverse-synthetic-datasets, scope: "Whole post (AgentInstruct)"}
  - {id: tb-persona-generators-simulate-human-characters-across-a-controllable-range-of-points-of-view, scope: "Whole post"}
  - {id: tb-schooling-language-models-in-math, scope: "Whole post (GOAT)"}
  - {id: tb-better-teachers-make-better-students, scope: "Whole post (Orca 2)"}
verified: false
---
# Fine-tuning: adapters, merging, editing and synthetic data

A pretrained model predicts web text. Fine-tuning trains it further on a smaller dataset, so it does one job well. This lesson asks
four practical questions: which weights to change, how to combine several fine-tuned models, how to fix one fact, and where the
fine-tuning data comes from.

## Which weights? LoRA and adapters

Full fine-tuning updates every weight and needs optimizer states for all of them. **LoRA** freezes the pretrained weight matrix
$W$ ($d_{out} \times d_{in}$) and learns a low-rank change:

$$W' = W + \frac{\alpha}{r} B A, \qquad A: r \times d_{in}, \quad B: d_{out} \times r, \quad r \ll d$$

- **Trainable parameters:** $r(d_{in} + d_{out})$ instead of $d_{in} d_{out}$. For a 4096 × 4096 matrix with $r = 8$:
  65,536 instead of 16.8 million, 0.4%.
- **Zero start:** $B$ starts at zero, so $BA = 0$ and the model begins exactly as the pretrained one. $A$ starts random, so the
  gradient of $B$ is not zero.
- **One file per task:** an adapter is a few megabytes. One base model can switch adapters per request.

Adapters have become building blocks. **Text-to-LoRA** trains a network that reads a task description and *outputs* a LoRA adapter for
Mistral-7B-Instruct. It was trained on 479 tasks and makes adapters for tasks it never saw
(tb-text-to-lora-generates-task-specific-lora-adapters-directly-from-natural-language-descriptions). **SEMI** adds a new input type,
such as satellite images or molecule graphs, to an LLM from as few as 32 examples: one shared projector, adjusted per domain by
generated LoRA adapters (tb-semi-sample-efficient-modality-integration-tackles-new-domains-with-few-shot-examples).

**Surgical fine-tuning** asks *where* the new data differs. Early layers compute basic features, late layers map features to outputs.
If only the look of the inputs changed (noise, blur), tune the early layers. If the inputs look the same but the labels change, tune
the late layers. On corrupted CIFAR images, tuning the right block reached 82.8% against 79.9% for tuning all layers
(tb-surgical-fine-tuning-modifies-layers-based-on-data-differences).

## Combining models: task vectors and merging

Fine-tune one base model on several tasks, and you get several sets of weights. A **task vector** is
$\tau = \theta_{\text{fine-tuned}} - \theta_{\text{base}}$. Merging adds task vectors to the base, with no training data needed.

Plain averaging of the models can fail. Two models may use the *same* weights for different jobs: one to spot HTML, the other to spot
city names. Averaging blurs both. **Localize-and-Stitch** finds a small, sparse set of the most important weights for each task and
stitches those regions into the base, so they rarely overlap. Merged RoBERTa models scored 75.9 on GLUE, against 73.9 for the best
earlier merge and 81.1 for separate models: a merge is cheaper, but still below one model per task
(tb-localize-and-stitch-improves-methods-for-merging-and-fine-tuning-multiple-models).

Sakana let an **evolutionary search** (CMA-ES) choose the merge recipe: which methods (TIES, DARE), which weights, which layers to
stack. Merging a Japanese model with two math models gave 55.2% on Japanese grade-school math, more than any parent (at most 30.0%)
(tb-researchers-developed-automated-system-for-efficient-model-merging).

## Fixing one fact: model editing

The prime minister changes. Retraining is too expensive; fine-tuning on one fact can damage others. **SERAC** leaves the model alone
and wraps it (tb-update-any-language-model):

```
 query ──→ scope classifier: is it about an edited fact?
              │ yes                         │ no
              ▼                             ▼
   counterfactual model + edit memory    base model, unchanged
```

Two numbers measure an edit: **edit success** on queries about the edited fact (higher is better) and **drawdown** on all other queries
(lower is better). This is the same idea as retrieval in weeks 13 to 18: keep facts outside the weights, where they are easy to change.

## Where the data comes from: synthetic data done well

Lesson 1 showed what goes wrong with careless synthetic data. The posts show four ways to do it well:

1. **Generate several, keep the best.** Synthetic data is cheap, so generate many responses per prompt and select by the property you
   want. Cohere's *active inheritance* picked the least toxic of several responses, and fine-tuning on them made Mixtral produce less
   toxic text (tb-active-inheritance-a-smarter-way-to-train-models-with-synthetic-data).
2. **Seed from real data.** *AgentInstruct* starts from a large, varied collection of raw text and lets agent teams turn each text into
   prompts, then into responses. The data inherits the variety of the real text. Orca 3 (Mistral-7B) beat Mistral-7B-Instruct on 13
   of 14 benchmarks (the AgentInstruct post).
3. **Optimize for diversity directly.** Asking an LLM to "answer as a [group] member" gives average answers. Google evolved *code* that
   writes persona prompts and scored it on how much of the range of possible answers the personas covered: 82% of the possible responses
   to test questionnaires (tb-persona-generators-simulate-human-characters-across-a-controllable-range-of-points-of-view).
4. **Write the steps out.** GOAT fine-tuned on arithmetic broken into partial products: 123 × 321 = 123 × 300 + 123 × 20 + 123 × 1.
   On 5-digit multiplication it reached 96.7%, where GPT-4 scored 0% (tb-schooling-language-models-in-math).

**Distillation** trains a small student on a big teacher's outputs. Orca 2 adds a twist: the teacher uses the reasoning strategy that
works best *for the student* on each task (step by step, recall then answer, and so on), and the student learns to choose a strategy
without being told (tb-better-teachers-make-better-students).

## Summary

- LoRA trains $r(d_{in} + d_{out})$ parameters per matrix; $B = 0$ at the start keeps the model unchanged until training moves it.
- Tune the early layers when inputs look different, the late layers when the labels change.
- A task vector is fine-tuned minus base weights. Sparse, non-overlapping task vectors merge better than plain averages.
- Model editing keeps new facts outside the base model and routes only the relevant queries to them.
- Good synthetic data is selected, seeded from real text, measured for diversity, and spells out the steps.
