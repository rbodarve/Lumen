---
id: w45-02-the-encoder-decoder-model
title: The encoder-decoder model in PyTorch
week: 45
order: 2
minutes: 35
objectives:
  - trace the tensors through the Encoder, the one-step Decoder and the Seq2Seq loop
  - explain what the context vector is in a two-layer LSTM
  - explain teacher forcing, and how the notebook decides it per time step
  - count the model's parameters, including PyTorch's two LSTM bias vectors
sources:
  - {id: nu-ccdeplrl, scope: "6 - Self Attention with Neural Networks/python/1_Sequence_to_Sequence_Learning_with_Neural_Networks.ipynb (Encoder: embedding, dropout, 2-layer LSTM returning hidden and cell; Decoder: one step, unsqueeze, LSTM, fc_out; Seq2Seq: outputs tensor, <sos> input, teacher_forcing_ratio, argmax; paper uses 4 layers and 1000 dimensions; uniform(-0.08, 0.08) initialisation; count_parameters)"}
verified: false
---
# The encoder-decoder model in PyTorch

The notebook's model has three parts: an **encoder** that reads the German sentence, a **decoder** that writes the English one word by word, and a `Seq2Seq` module that runs the loop between them.

```text
German ids ──Embedding(V_de, 256)──▶ LSTM 2 layers, 512 ──▶ (h, c) per layer = context
                                                                    │
<sos> ──Embedding(V_en, 256)──▶ LSTM 2 layers, 512 (starts from the context) ──▶ Linear(512, V_en) ──▶ next word
  ▲                                                                                        │
  └─────────────── true next word (teacher forcing) or predicted word ◀───────────────────┘
```

## The encoder

The encoder embeds the source ids, applies dropout and runs a two-layer `nn.LSTM` over the whole sentence at once. It returns only `hidden` and `cell`: the final hidden and cell state of **each** layer, shape [2, batch, 512]. Together they are the context vector. The decoder's layer l starts from the encoder's layer l, which is why the notebook asserts that both have the same number of layers and the same hidden size.

The LSTM's `dropout=0.5` argument acts only between the two layers, not inside a layer and not after the top layer. The separate `nn.Dropout` acts on the embeddings.

## The decoder: one step at a time

`Decoder.forward` takes one token per sentence, shape [batch]. It adds a length-1 time axis with `unsqueeze(0)`, embeds the token, runs one LSTM step from the previous (hidden, cell) and maps the top layer's output to V_en scores with `fc_out`. The decoder must run step by step because each input depends on the previous output.

## The loop and teacher forcing

`Seq2Seq.forward` fills an `outputs` tensor of shape [target length, batch, V_en]. The first decoder input is `<sos>`. At each step t from 1:

1. Run the decoder and store its scores in `outputs[t]`.
2. Draw one random number. With probability `teacher_forcing_ratio` (0.5 in training), the next input is the true word `trg[t]`; otherwise it is the model's own best guess, `argmax`.

**Teacher forcing** feeds the true word, so one early mistake does not spoil the rest of the sentence during training. Its cost is a mismatch: at test time the model always reads its own guesses, which it saw only half the time in training.

The notebook draws the random number once per time step, so the whole batch is teacher-forced or not together, not each sentence separately. `outputs[0]` stays all zeros, and the loss later drops that row. The notebook's diagram shows the last prediction as `<eos>`; it is the model's guess ŷ₄, which should be `<eos>` but need not be.

## Parameter count

PyTorch's LSTM has **two** bias vectors per gate block, `b_ih` and `b_hh`, so a layer has 4 × (h × (inputs + h) + 2h) parameters. Keras uses one bias. With hidden size 512:

| Part | Parameters |
|---|---|
| LSTM layer 1 (input 256) | 4 × (512 × 768 + 1,024) = 1,576,960 |
| LSTM layer 2 (input 512) | 4 × (512 × 1,024 + 1,024) = 2,101,248 |
| Each embedding | V × 256 |
| `fc_out` | 512 × V_en + V_en |

With V_de = 7,853 and V_en = 5,893, the total is 13,898,501, the number the notebook's `count_parameters` prints in its saved output. About 3 million sit in `fc_out` alone. The paper used 4 layers with 1,000-dimensional embeddings and states. The notebook says so and keeps its smaller model to save training time.

## Initialisation

Following the paper, every parameter is drawn from U(−0.08, 0.08), embeddings and biases included. `model.apply(init_weights)` calls the function on every sub-module. Each call re-initialises all parameters under that module, so it is repeated work, but the result is correct.

## Summary

- The context vector is the encoder's final (h, c) for every layer.
- The decoder runs one step per output token, starting from `<sos>`.
- Teacher forcing feeds the true word with a set probability; the notebook decides once per step for the whole batch.
- PyTorch LSTM layers have 4 × (h × (inputs + h) + 2h) parameters.
