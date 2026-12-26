---
id: w07-04-pretrained-models
title: "Pretrained language models: ELMo, GPT, BERT, T5, and the research around them"
week: 7
order: 4
minutes: 50
objectives:
  - compare CBOW, ELMo, GPT, BERT and T5 by architecture, context and pretraining task
  - explain why GPT needs a causal mask and how BERT avoids the same problem
  - write any task in T5's text-to-text form
  - choose an encoder or a decoder for a 2026 task
  - place a research post in the map of the week
sources:
  - {id: dlai-slides-nlp, scope: "C4_W3.pdf p. 25-42 (ELMo, GPT, BERT, T5)"}
  - {id: dlai-nlp-guide, scope: "Whole guide (tasks, models, controversies)"}
  - {id: tb-agents-come-to-speech-recognition, scope: "Decomposing transcript corrections into locate, interpret, and edit steps; S2ER metric"}
  - {id: tb-energy-based-transformers-ebts-use-gradient-descent-to-gradually-predict-the-next-token, scope: "Energy-based next-token prediction, iterative refinement, and perplexity comparison versus transformers"}
  - {id: tb-atlas-a-transformer-like-architecture-can-process-a-context-window-as-large-as-ten-million-tokens, scope: "Test-time weight-updating memory module replacing attention for very long context"}
  - {id: tb-meta-researchers-build-llama-style-models-that-recall-details-without-needing-more-computing-resources, scope: "Product-key memory layers: factored half-key lookup scales to millions of trainable keys"}
  - {id: tb-new-byte-based-model-beats-llama-3-on-spelling-noise-and-translation, scope: "Entropy-driven dynamic byte patching as a tokenizer-free alternative to subword tokens"}
  - {id: tb-mamba-a-new-approach-that-may-outperform-transformers, scope: "Selective SSMs: input-dependent parameters let a recurrent model ignore irrelevant tokens"}
  - {id: tb-agent-develops-language-skills-through-simulated-exploration-tasks, scope: "Language grounding via RL exploration; algorithm choice (DREAM) determined whether language emerged"}
  - {id: tb-researchers-find-new-strategies-to-accelerate-transformer-architecture, scope: "Sparse, factorized, and memory-augmented attention variants and their speed-accuracy tradeoffs"}
  - {id: tb-machine-learning-model-trained-to-translate-1-000-languages, scope: "Monolingual denoising plus back-translation and language-ID filtering for low-resource translation"}
  - {id: tb-nlp-model-translates-200-different-languages, scope: "Teacher-student embedding mining for parallel data; mixture-of-experts layers per language"}
  - {id: tb-ai-learns-to-mimic-conversational-pauses-and-interruptions, scope: "Cross-attention between two speaker streams; duration modeling to remove repeated tokens"}
  - {id: tb-pale-transformer, scope: "Row-and-column strided self-attention patterns for cheaper vision transformers"}
  - {id: tb-pile-on-the-layers, scope: "Residual scaling and init to prevent large early updates, enabling very deep transformers"}
  - {id: tb-from-sequences-to-symbols, scope: "Train a transformer to map number sequences to expressions; evaluate by predicted terms."}
  - {id: tb-perceptrons-are-all-you-need, scope: "Gated MLP block replaces self-attention; roughly matches BERT on language and vision."}
  - {id: tb-transformers-smarter-than-you-think, scope: "Freeze core transformer layers and tune only edge parameters; works cross-domain."}
  - {id: tb-what-ai-knows-about-proteins, scope: "Filter self-attention weights to find amino-acid pairs that match structural contacts."}
  - {id: tb-transformer-variants-head-to-head, scope: "Six long-sequence tasks standardize comparisons; Pathfinder-X stumped all tested models."}
  - {id: tb-sharper-eyes-for-vision-language, scope: "Further pretrain the vision backbone on object tags; gains come from better image features."}
  - {id: tb-better-zero-shot-translations, scope: "Dropping a middle encoder residual connection breaks word-order bias; raises zero-shot BLEU."}
  - {id: tb-better-language-through-vision, scope: "Retrieve images for tokens via nearest neighbor, then pretrain BERT to predict them too."}
  - {id: tb-the-measure-of-a-muppet, scope: "Linear probes on frozen embeddings test whether models encode object mass, length, price."}
  - {id: tb-do-muppet-have-common-sense, scope: "Measure attention weights and gradient attributions between question concepts and correct answers."}
  - {id: tb-transformers-transformed, scope: "Reversible residual layers and LSH-bucketed attention reduce memory and compute for long sequences."}
  - {id: tb-upgrading-softmax, scope: "Sigmoid-tree weights in one softmax approximate mixture-of-softmaxes at near-softmax training cost."}
  - {id: tb-neural-networks-study-math, scope: "Encode expression trees as token sequences; use beam search and verify outputs."}
  - {id: tb-language-modeling-on-one-gpu, scope: "Single-head attention and simplified feed-forward can yield competitive language models."}
  - {id: tb-finer-tuning, scope: "Linearly aligning general and domain word embeddings outperforms fine-tuning, especially with small data."}
  - {id: tb-two-steps-to-better-summaries, scope: "Feeding an extractive summary to a GPT-style model improves abstractive summarization quality."}
  - {id: tb-speech-recognition-with-an-accent, scope: "Fine-tuning the layers nearest the input adapts speech models to accents and ALS speech."}
  - {id: tb-bert-is-back, scope: "Training data, batch size, steps, and dropping NSP can matter more than architecture changes."}
verified: false
---
# Pretrained language models: ELMo, GPT, BERT, T5, and the research around them

Lessons 1 to 3 built the parts. This lesson shows how four famous models put them together, and what each one learns before it is
used. All four are **pretrained**: first trained on a lot of unlabelled text, then adapted to a task. Then it places them in 2026, and
gives you a map of the week's research posts.

## How much context?

Fill the gap: "... they were on the right side of the \_\_\_". The answer depends on context (C4_W3.pdf p. 27-30):

- "... they were on the right side of the **street**."
- "The legislators believed that they were on the right side of **history**, so they changed the law."

CBOW (lesson 1) sees a fixed window of a few words on each side. It cannot see "legislators" or "changed the law". Each model below
widens the context.

## Four models, four answers

| Model | Architecture | Context | Pretraining task |
|---|---|---|---|
| CBOW | feed-forward network | fixed window | predict the center word |
| ELMo | bidirectional LSTM | full sentence, both directions | predict the next word, forward and backward |
| GPT | transformer **decoder** | left only (uni-directional) | predict the next word |
| BERT | transformer **encoder** | full sentence, both directions | masked words + next sentence prediction |
| T5 | transformer **encoder-decoder** | both directions | text-to-text, many tasks |

(Summary table: C4_W3.pdf p. 42.)

**ELMo** runs one LSTM left to right and one right to left. The two hidden states at a word together give its embedding, so `right`
gets a vector shaped by the whole sentence (p. 31). This is a **contextual embedding**: the same word gets different vectors in
different sentences.

**GPT** uses the decoder of lesson 3, with the causal mask. It predicts each word from the words before it only (p. 32-34). Why not let
it see both sides? With full self-attention, the word to predict would be among the inputs, and "each word can peek at itself"
(p. 33). The mask forbids the peek. That makes GPT a natural **generator**: it writes text one token at a time.

**BERT** uses the encoder: self-attention without a mask, so every word sees both sides (p. 35). It avoids the peek in another way: it
hides the words to predict. Two pretraining tasks (p. 36-38):

1. **Masked language modeling.** Replace some words with a mask token and predict them: "... on the [MASK] side [MASK] history ..."
   gives `right` and `of`.
2. **Next sentence prediction (NSP).** Given sentences A and B, predict whether B really follows A. "So they changed the law" follows
   the legislators sentence. "Then the bunny ate the carrot" does not.

A later study found that NSP was not needed. RoBERTa kept BERT's architecture, removed the NSP loss, and trained on 10 times more data
(16 GB to 160 GB) with much larger batches and more steps. It beat BERT on GLUE, SQuAD and RACE (tb-bert-is-back). The training recipe
mattered more than the architecture change.

**T5** keeps both halves of the 2017 transformer: an encoder that reads the input with full context, and a decoder that writes the output
(p. 39). Every task becomes **text to text** (p. 40-41). A prefix in the input names the task:

| Input | Output |
|---|---|
| `Classify: Learning from deeplearning.ai is like...` | `5 stars` |
| `Summarize: It was the best of times...` | `It was alright` |
| `Question: When is Pi day?` | `March 14` |

One model, one loss, many tasks.

## Encoders, decoders and 2026

The NLP guide (dlai-nlp-guide, updated January 2023) is a tour of the field from just before the chatbot boom. It lists the tasks NLP
solves: sentiment and toxicity classification, translation, named entity recognition, spam detection, grammar correction, topic
modeling, text generation, information retrieval, summarization and question answering. It also covers the main controversies:
models that repeat the biases of their web data ("stochastic parrots"), fluent text mistaken for understanding, energy use, high cost,
and black-box decisions. Read it for this map. Its model list (GPT-3, LaMDA) is out of date.

What changed since then:

- **Decoder-only models won generation.** Chat assistants, coding assistants and most open models (Llama, Qwen, Gemma) are GPT-style
  decoders. Weeks 8 to 11 cover how they are pretrained, fine-tuned and aligned.
- **Encoders are still the tool for embeddings and classification.** A BERT-style encoder reads the whole text at once, so it is cheap
  and strong for search, classification and reranking. Weeks 13 to 18 use embedding models for retrieval.
- **T5-style encoder-decoders** remain common for translation and summarization, but most new general models are decoders.

A rule of thumb: to **generate** text, use a decoder. To **represent** text as a vector or a label, an encoder is often enough.

## The week's research posts

The Batch posts of this week (all offline) show the transformer being questioned and stretched. Read them by theme:

1. **Replacing attention.** Attention costs grow with the square of the sequence length. *Mamba* (2024) is a selective state space
   model: its cost grows linearly, and input-dependent parameters let it ignore unimportant tokens. A 1.4-billion-parameter Mamba
   produced 1,446 tokens per second against 344 for a 1.3-billion transformer (tb-mamba-a-new-approach-that-may-outperform-transformers). *gMLP* (2021) replaced attention with a gated
   MLP over a fixed sequence length and roughly matched BERT (perplexity 4.28 against 4.17; tb-perceptrons-are-all-you-need). Also:
   Atlas (test-time memory for 10-million-token contexts), energy-based transformers, product-key memory layers.
2. **Cheaper attention.** Sparse, factorized and memory-augmented variants; the Reformer's hashing and reversible layers; strided
   patterns for vision; a benchmark of six long-sequence tasks that compares them fairly; deep transformers that train stably with
   residual scaling; a single-head model on one GPU; a softmax upgrade.
3. **Tokenizers.** The *Byte Latent Transformer* (2025) drops the tokenizer. A small byte-level model measures how predictable the next
   byte is and starts a new group where it is hard to predict. At 8 billion parameters it averaged 61.1% on seven benchmarks against
   60.0% for Llama 3 (tb-new-byte-based-model-beats-llama-3-on-spelling-noise-and-translation). Compare this with the preprocessing of lesson 1.
4. **What BERT-style models know.** RoBERTa (above); linear probes for physical properties; attention weights and common sense;
   grounding words in images; aligning domain embeddings; tuning only the edge layers of a frozen transformer; vision-language
   features.
5. **Translation and speech.** Models for 200 and 1,000 languages; better zero-shot translation; conversational pauses; accents;
   agents that correct transcripts.
6. **Transformers beyond prose.** Symbolic math, number sequences, protein contacts in attention weights, two-step summaries, language
   learned through exploration.

Each post takes 2 to 6 minutes. For each one, ask: which part of lessons 1 to 4 does it change, and what does it trade away?

## Summary

- Context grows from CBOW's window to ELMo's bidirectional LSTM to transformers that see the whole text.
- GPT: decoder, left context, next-word prediction. Good at generating.
- BERT: encoder, both sides, masked words (+ NSP, which RoBERTa showed is not needed). Good at representing.
- T5: encoder-decoder, every task as text to text with a task prefix.
- In 2026, decoders dominate generation; encoders remain the default for embeddings, search and classification.
