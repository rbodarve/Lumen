---
id: w46-05-the-seq2seq-modeling-deck
title: The Seq2Seq Modeling deck, step by step
week: 46
order: 5
minutes: 30
objectives:
  - trace the deck's toy English-to-Tagalog model from embeddings to the output softmax
  - explain what "more LSTM cells" and "more layers" mean in terms of hidden size and depth
  - count the toy model's parameters and break down the 384 million parameters of Sutskever et al.
  - name two simplifications in the deck's pictures
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/Sequence to Sequence Modeling.pdf ('Lets go' → 'Tara', 'I am Elizer' → 'Ako si Elizer'; different input and output lengths; embedding layer with 2 values per token; English tokens Lets, us, go, <EOS> and Tagalog tokens at, Tara, ba, <EOS>; additional LSTM cells and a second layer; context vector = long and short term memories of both layers; decoder with its own weights, starting from <EOS> as in the original paper; fully connected layer 2 inputs, 4 outputs, softmax; 'Tara' then <EOS>; stop at <EOS> or a maximum length; original paper: 160,000 input tokens, 80,000 output tokens, 1,000 embedding values, 4 layers of 1,000 cells, 384,000,000 weights and biases; seq2seq as a step towards Transformers and GPT)"}
verified: false
---
# The Seq2Seq Modeling deck, step by step

This deck teaches the encoder-decoder model with one tiny example: translate the English "Let's go" into the Tagalog "Tara". Its pictures follow the StatQuest style, with every weight drawn. This lesson traces the example, translates its words into the terms of weeks 44 and 45, and scales it up to the original paper.

## The problem

Translation maps a sequence to a sequence. Input sentences differ in length, output sentences differ in length, and a translation can be shorter or longer than its source: two English words become one Tagalog word here. LSTMs handle variable lengths, and an embedding layer turns each token into numbers, as in week 44.

## The toy model

```text
Encoder                                  Decoder
"Lets"   "go"                            "<EOS>" "Tara" …
   │      │                                 │       │
embedding (4 tokens → 2 values)          embedding (4 Tagalog tokens → 2 values)
   │      │                                 │       │
LSTM layer 1, 2 units                    LSTM layer 1, 2 units  ◀─ starts from the context
LSTM layer 2, 2 units ─▶ context ──────▶ LSTM layer 2, 2 units
                                            │
                                         Linear(2 → 4) + softmax over at, Tara, ba, <EOS>
```

- **Vocabularies.** English: "Lets", "us", "go", <EOS>. Tagalog: "at", "Tara", "ba", <EOS>. Each token is a **one-hot** vector of length 4 entering the embedding layer.
- **"More LSTM cells"** is the hidden size. The deck's two cells per layer are a layer with 2 units, so each state (h and c) has 2 numbers.
- **"More layers"** is depth. Layer 2 reads the outputs of layer 1 at every step.
- The **context vector** is the final long-term (c) and short-term (h) memory of **both** layers. This is the (h, c) per layer of week 45's notebook 1.
- The **decoder** has its own weights. Each layer starts from the encoder's matching layer.

## Decoding

The decoder's first input is <EOS>. The deck says this follows the original paper: Sutskever et al. end each input sentence with <EOS> and then start producing the output, so <EOS> doubles as the start signal. Week 45's notebook used a separate `<sos>` token instead; both work.

The top layer's output goes through `Linear(2, 4)` and a softmax. On the deck's numbers, the first scores (−0.9, 6.0, −2, −0.2) give "Tara" a probability of 0.997. (The slide's softmax row shows 1 under both "Tara" and <EOS>; with these scores <EOS> gets 0.002.) "Tara" becomes the next input. The next scores (−2, 0.2, −2, 6.5) give <EOS> 0.998, so decoding stops. In general the decoder stops at <EOS> or at a maximum length, as in week 45's `max_output_length=25`.

## Counting the parameters

With one bias vector per gate block, an LSTM layer has 4 × (h × (inputs + h) + h) parameters (week 44). The toy model:

| Part | Parameters |
|---|---|
| Two embeddings, 4 × 2 each | 16 |
| Four LSTM layers (input 2, 2 units), 40 each | 160 |
| Linear(2, 4) with bias | 12 |
| Total | 188 (220 with PyTorch's two bias vectors) |

The original model had 160,000 input tokens, 80,000 output tokens, 1,000-dimensional embeddings and 4 layers of 1,000 units in each LSTM:

| Part | Parameters |
|---|---|
| Embeddings: (160,000 + 80,000) × 1,000 | 240,000,000 |
| 8 LSTM layers (input 1,000, 1,000 units) | 64,032,000 |
| Output layer: 1,000 × 80,000 + 80,000 | 80,080,000 |
| Total | 384,112,000 |

The deck's 384,000,000 is the paper's rounded figure. The weights alone give exactly 384 million; biases add 112,000. The paper's "64M pure recurrent connections" are the LSTM weights. Almost two thirds of the model is the embedding tables. These figures were computed with a script.

## Two simplifications

1. **Separate cells.** The deck says the two cells per layer "have their own separate sets of weights and biases", and draws them side by side. In a real LSTM layer the units are coupled: each unit's gates read the **whole** previous hidden state, through a 2 × 2 recurrent matrix. Two independent single-unit LSTMs would have fewer parameters and could not exchange information.
2. **The vocabulary.** "Let's go" uses the tokens "Lets" and "go". The deck's third English word, "us", never appears in the example. A real vocabulary also needs padding and unknown-word tokens (week 45, lesson 1).

The deck ends by calling seq2seq a step towards Transformers and GPT. GPT models keep only the decoder side: a stack of masked self-attention layers, with no encoder and no encoder-decoder attention.

## Summary

- The toy model: 2-value embeddings, two LSTM layers of 2 units, context = (h, c) of both layers, Linear(2, 4) + softmax.
- The decoder starts from <EOS> (the paper's convention) and stops at <EOS> or a length limit.
- Toy model: 188 parameters; Sutskever et al.: 384 million, 240 million of them in embeddings.
- LSTM units in one layer are coupled through the recurrent matrix; they are not separate cells.
