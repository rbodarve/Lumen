---
id: w07-01-tokenization
title: "Tokenization"
week: 7
order: 1
minutes: 50
objectives:
  - explain why models work on tokens, and compare character, word and subword vocabularies
  - "describe byte-pair encoding: training merges and applying them to encode text"
  - estimate token counts, and connect them to context limits and cost
  - "recognise tokenizer gotchas: leading spaces, numbers, other languages, special tokens"
  - avoid the training/inference mismatch caused by concatenating token lists
sources:
  - {id: hamel-tokenizer-gotchas, scope: "Whole note: concatenating tokens vs strings, add_special_tokens, chat templates", page: 1}
  - {id: llmeng-token-counter, scope: "Token counter script (needs tiktoken and an internet connection on first run; optional)"}
  - {id: fsdl-llm-foundations, scope: "Inputs and input embedding (the tokenization part of the lecture)", page: 5}
verified: true
---
# Tokenization

A language model can't read text; it reads integers. **Tokenization** is the translation step, and it
quietly explains a lot of LLM behaviour: why "count the r's in strawberry" is hard, why some languages
cost twice as much per sentence, and why a prompt that works in one framework misbehaves in another.

## What a token is

The model has a fixed **vocabulary** of pieces (tokens), each with an integer ID. Text is split into
those pieces; the IDs index into the embedding table (next lesson). Three ways to choose the pieces:

| Unit | Vocabulary | Sequence length | Problem |
|---|---|---|---|
| characters | tiny (~100) | very long | the model must learn spelling before meaning; long sequences are expensive |
| words | huge (millions, and growing) | short | unknown words are unrepresentable; misspellings, code and names break it |
| **subwords** | ~30k-200k | medium | the practical compromise, used by every modern LLM |

With subwords, common words are single tokens and rare ones split into pieces: "tokenization" might
become "token" + "ization". Nothing is ever out-of-vocabulary, because the fallback is individual
characters (in practice, individual bytes).

## Byte-pair encoding (BPE)

The standard algorithm, used by GPT-style models. **Training** the tokenizer on a corpus:

1. Start with every word split into characters (or bytes).
2. Count every adjacent pair across the corpus.
3. Merge the most frequent pair everywhere, and record the merge.
4. Repeat until the vocabulary reaches the target size.

On the toy corpus `lower ×5, lowest ×2, newer ×6, wider ×3`, the first six merges are:

```
('e', 'r') → 'er'      ('w', 'er') → 'wer'     ('l', 'o') → 'lo'
('e', 'wer') → 'ewer'  ('n', 'ewer') → 'newer' ('lo', 'wer') → 'lower'
```

**Encoding** applies the recorded merges in the same order: "lower" becomes one token `['lower']`,
"slower" becomes `['s', 'lower']`, and "newest" stays as six characters, because no merge covers it.
That's exercise 1-3, and it's the whole algorithm.

Real tokenizers add details: they work on **bytes** (so any Unicode text is encodable), they keep the
leading space as part of a token, and they never merge across certain boundaries.

## Counting tokens, and why you care

Rules of thumb for English text with a modern tokenizer:

- about **4 characters** per token, or **0.75 words** per token, so ~1.3 tokens per word
- a 500-word email ≈ 650 tokens; this lesson ≈ 1,500 tokens
- code, JSON and unusual names use more tokens per character

This matters for three practical reasons:

1. **Cost**: APIs charge per input and output token.
2. **Context limits**: a model's context window is measured in tokens, and everything (system prompt, history, retrieved documents, the answer) shares it.
3. **Latency**: generation time scales with the number of output tokens.

To count exactly you need the model's own tokenizer, e.g. `tiktoken` for OpenAI models or the tokenizer
that ships with an open-weight model. (`tiktoken` downloads its vocabulary on first use, so it needs an
internet connection once; it isn't installed in your offline environment. The estimates above are enough
for planning; week 10's context-engineering lesson tells you to measure the real numbers.)

## Gotchas

- **Leading spaces matter.** " the" and "the" are usually different tokens. Prompts ending with a trailing
  space often produce worse output, because the model expects the space to belong to the next token.
- **Numbers split oddly.** Digits may be grouped in ones, twos or threes, so arithmetic on long numbers is
  harder than it looks. Character-level questions ("how many r's in strawberry") are hard for the same
  reason: the model never sees the letters.
- **Other languages and scripts cost more.** The same sentence can take 2-3× more tokens in a
  non-English language, and that's the price and context limit too.
- **Special tokens** mark structure: beginning-of-sequence, end-of-sequence, padding, and chat-role
  markers like `<|im_start|>`. The model was trained with them in specific places; a **chat template**
  puts them there for you.

**Hamel's tokenizer gotcha**, worth internalising before week 8's fine-tuning: encoding two strings and
concatenating the token lists is *not* the same as encoding the concatenated string. `enc("Ok\n") + enc("<|im_start|>")`
can differ from `enc("Ok\n<|im_start|>")`. In his example, with a Mistral-based model, the second version silently **drops the newline** before
the special token. With ordinary text, pieces can also merge across the boundary: "low" + "er" may become one token.
Frameworks that build prompts by concatenating token lists can therefore produce sequences the model
never saw in training, and nothing warns you. Check by decoding the exact IDs you send to the model and comparing them with the
training data, and prefer building the string first, then encoding it once.

## Summary

- Models read token IDs from a fixed vocabulary; subword tokenizers (~30k-200k) balance vocabulary size against sequence length.
- BPE trains by repeatedly merging the most frequent adjacent pair, and encodes by replaying the merges in order.
- English: ~4 characters or 0.75 words per token. Tokens set cost, context limits and latency.
- Leading spaces, digits and non-English scripts behave unintuitively; special tokens and chat templates carry structure.
- Never concatenate token lists where you meant to concatenate strings.

**Read next:** Hamel Husain's "Tokenization Gotchas"; the FSDL LLM foundations lecture's tokenization section.
