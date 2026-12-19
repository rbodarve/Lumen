---
id: w11-04-what-models-know-and-systems
title: "What models know, how we look inside, and models as parts of systems"
week: 11
order: 4
minutes: 35
objectives:
  - probe a model's factual knowledge with cloze prompts and precision at 1
  - explain why logic benchmarks need many premises and structures
  - describe what an attribution graph shows about a model's internal steps
  - explain test-time training as an alternative to attention over a long context
  - build a generate-and-verify loop from a generator and a scorer
sources:
  - {id: tb-what-language-models-know, scope: "Whole post (LAMA)"}
  - {id: tb-large-nlp-models-struggle-with-logical-reasoning, scope: "Whole post (FOLIO)"}
  - {id: tb-anthropic-experiment-finds-claude-shows-signs-of-unprompted-reasoning, scope: "Whole post"}
  - {id: tb-test-time-training-end-to-end-ttt-e2e-retrains-model-weights-to-handle-long-inputs, scope: "Whole post"}
  - {id: tb-llms-learn-to-caption-images-video-and-audio-without-further-training, scope: "Whole post (MILS)"}
  - {id: tb-gill-an-innovative-approach-to-multimodal-model-training, scope: "Whole post"}
  - {id: tb-alphageometry-a-system-that-nears-expert-proficiency-in-proving-complex-geometry-theorems, scope: "Whole post"}
verified: false
---
# What models know, how we look inside, and models as parts of systems

Lessons 1 to 3 trained a model. This lesson asks what came out: what the model knows, whether it reasons, and what happens inside.
It ends with the pattern behind many strong systems: a language model that proposes, and something else that checks.

## Probing knowledge with cloze prompts

**LAMA** turned facts from knowledge bases into fill-in-the-blank sentences: "Dante was born in \_\_\_." A pretrained model with no
fine-tuning fills the blank; the score is **precision at 1**, the share of facts where the top prediction is right
(tb-what-language-models-know). BERT-Large was the best model overall, and best on facts from Google-RE and ConceptNet. It was only half
as accurate as task-specific systems on the SQuAD part, which has longer, more complex sentences, and it struggled when a fact had
several subjects or answers.

Two lessons for any probe:

- A wrong answer may mean the model lacks the fact, or that this **wording** did not trigger it. Try several templates.
- Recall the SSRL post (lesson 3): a model asked many times often finds an answer it rarely gives first. Knowledge in the weights is not
  the same as knowledge the model *uses*.

## Testing logic

Earlier logic tests had small vocabularies, at most five premises and fewer than 50 logical structures; a model could pass on
patterns. **FOLIO** has more than 1,400 examples with up to eight premises and 76 structures. Each asks whether a conclusion is true,
false or unknown given the premises; random guessing scores 33.3%. Fine-tuned RoBERTa-large reached 62.1%; GPT-3 given eight examples
in the prompt reached about 43% (tb-large-nlp-models-struggle-with-logical-reasoning). The post dates from 2022; reasoning models
(lesson 3) do much better. The method lasts: a benchmark must vary structure, or it measures memorized patterns.

## Looking inside: attribution graphs

Anthropic replaced the feed-forward layers of Claude 3.5 Haiku with **cross-layer transcoders**: layers whose large hidden layer is
sparse, so each active unit tends to stand for one concept, a **feature**. Tracing which features drive which gives an
**attribution graph** of the computation for one prompt
(tb-anthropic-experiment-finds-claude-shows-signs-of-unprompted-reasoning).

For "Fact: the capital of the state containing Dallas is", the graph showed two steps: a feature for "Texas" became active, and
together with "say a capital" it produced "Austin". The model did not jump straight from "Dallas" to "Austin". The authors checked
such graphs by intervening: change the internal "Texas" feature, and the answer changes accordingly. Interpretability turns "the model
seems to reason" into a claim you can test.

## Remembering a long input: test-time training

Attention looks at every earlier token, so each new token costs more than the last. **TTT-E2E** keeps attention to a fixed window and
stores older context differently: during inference, it **trains** some of its own weights on the context it has read, so the content is
compressed into weights. Training was set up so the model *learns how to learn* from its context. The time per token stays constant.
Its accuracy slightly exceeded a normal transformer on long contexts, except on needle-in-a-haystack recall of an exact short string
(tb-test-time-training-end-to-end-ttt-e2e-retrains-model-weights-to-handle-long-inputs). Compressed memory keeps the gist, not every
detail: compare Mamba (week 7) and Delethink (lesson 3).

## Models as parts of systems

Three posts join an LLM to another component instead of training one big model:

| System | The LLM does | The other part does |
|---|---|---|
| MILS | writes candidate captions | a multimodal embedding model scores how well each caption matches the image, video or audio |
| GILL | reads text and images, and produces image embeddings | a retriever finds an image, or a diffusion model draws one; a learned token decides which |
| AlphaGeometry | proposes an auxiliary construction (a new point or line) | a symbolic engine deduces everything that follows; repeat until the proof is found |

(tb-llms-learn-to-caption-images-video-and-audio-without-further-training, tb-gill-an-innovative-approach-to-multimodal-model-training,
tb-alphageometry-a-system-that-nears-expert-proficiency-in-proving-complex-geometry-theorems.)

MILS and AlphaGeometry share one loop: **generate, verify, keep the best, generate again.** MILS needs no captioning training at all:
the scorer steers the text model over a few rounds. AlphaGeometry solved 25 of 30 olympiad geometry problems, close to the 25.9 of
an average gold medallist. The same loop is behind RL with verifiable rewards (lesson 3); there the verifier trains the model, here it
guides the model at run time.

## Summary

- Cloze probes measure facts with precision at 1; a miss can be the wording, not the knowledge.
- Logic benchmarks need many premises and structures; FOLIO stumped 2022-era models.
- Attribution graphs from sparse features show internal steps (Dallas → Texas → Austin), checked by intervening on features.
- Test-time training stores long context in weights, at constant cost per token, but loses exact detail.
- Generate-and-verify loops let an LLM solve tasks it was never trained for, if something can score its attempts.
