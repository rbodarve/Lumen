---
id: w07-05-tiny-language-model
title: "A tiny language model"
week: 7
order: 5
minutes: 55
objectives:
  - assemble embeddings, blocks and an output head into a working language model
  - prepare next-token training data by shifting the sequence by one
  - train a character-level model and read its loss against the log-vocabulary baseline
  - generate text autoregressively, one token at a time
  - relate this 100k-parameter model to real LLM training
sources:
  - {id: fsdl-llm-foundations, scope: "Transformer hyperparameters and why they work so well", page: 11}
  - {id: umar-attention-is-all-you-need, scope: "Putting the pieces together (online)"}
verified: true
---
# A tiny language model

Everything from this week now fits together into a working language model: a tokenizer (here, characters),
an embedding table, transformer blocks and an output layer. Trained for a few seconds on a page of text, it
produces sentences in the style of its training data. It's the same basic architecture and the same pre-training objective as a
frontier model, with millions of times fewer parameters.

## The model

```python
class TinyLM(nn.Module):
    def __init__(self, vocab_size, d_model=64, n_heads=4, n_layers=2, ctx=16):
        super().__init__()
        self.ctx = ctx
        self.tok = nn.Embedding(vocab_size, d_model)      # token embeddings
        self.pos = nn.Embedding(ctx, d_model)             # learned positional embeddings
        self.blocks = nn.ModuleList(Block(d_model, n_heads) for _ in range(n_layers))
        self.ln = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size)        # logits over the vocabulary

    def forward(self, idx):                               # idx: (batch, T) token IDs
        B, T = idx.shape
        x = self.tok(idx) + self.pos(torch.arange(T))     # (B, T, d_model)
        for block in self.blocks:
            x = block(x)
        return self.head(self.ln(x))                      # (B, T, vocab_size)
```

Note the output shape: logits for **every position**, not just the last. Each position predicts *its* next
token, so one forward pass gives $T$ training signals. That, plus the causal mask, is what makes
pre-training efficient.

## The data: predict the next character

Take a text, map each character to an ID, and cut random windows. The target is the input shifted by one:

```python
text = ("the cat sat on the mat . the dog sat on the rug . a cat chased a dog . " * 12 +
        "the kitten drank milk . the puppy drank water . the man fed the cat . " * 12)   # 1,692 characters
chars = sorted(set(text))                                  # 22 distinct characters
stoi = {c: i for i, c in enumerate(chars)}
data = torch.tensor([stoi[c] for c in text])

def get_batch(data, batch_size, ctx, gen):
    ix = torch.randint(len(data) - ctx - 1, (batch_size,), generator=gen)
    x = torch.stack([data[i:i + ctx] for i in ix])         # (B, ctx)
    y = torch.stack([data[i + 1:i + ctx + 1] for i in ix])  # same, shifted by one
    return x, y
```

No labels are needed: the text labels itself. That's why pre-training scales to trillions of tokens.

## Training

Cross-entropy over the flattened positions, and the loop from week 6:

```python
loss = F.cross_entropy(model(xb).view(-1, vocab_size), yb.reshape(-1))
```

This model has 103,958 parameters. Its initial loss is 3.33, close to $\log 22 = 3.09$ (uniform guessing over
22 characters, the week 6 sanity check). After 400 AdamW steps at learning rate 3e-3, batch size 32, the loss
is 0.17 and the whole run takes four to five seconds on the CPU (it varies a little with machine load).

A loss of 0.17 on a repetitive corpus means it has largely memorised the text, which is fine here; the point
is to see the machinery work. On real corpora you'd watch validation loss, as in week 5.

**Perplexity** is the loss exponentiated, $e^{L}$: roughly "how many options the model is choosing between".
Loss 3.09 means 22 (no idea), while 0.17 means about 1.2 (nearly certain). It's the standard way language-model
quality is reported.

## Generation

Feed the prompt, take the logits at the **last** position, pick a token, append it, and repeat. The context is
capped at the model's window (`idx[:, -ctx:]`):

```python
@torch.no_grad()
def generate(model, idx, n_new, temperature=1.0, gen=None):
    for _ in range(n_new):
        logits = model(idx[:, -model.ctx:])[:, -1] / temperature
        probs = torch.softmax(logits, dim=-1)
        nxt = torch.multinomial(probs, num_samples=1, generator=gen)
        idx = torch.cat([idx, nxt], dim=1)
    return idx
```

Starting from "the", sampling gives:

```
the cat sat on the mat . the dog sat on the rug . a cat chased
```

Greedy decoding (always the most likely character) from "the cat sat on the " continues "mat . the do",
and from "the man fed the " continues "cat . the ". The model learned spelling, spacing and which
subjects go with which verbs, purely from next-character prediction. Lesson 6 covers the choice between
greedy and sampling properly.

## How this relates to a real LLM

| | TinyLM here | GPT-2 small | A 2026 frontier model (estimates; labs rarely publish these) |
|---|---|---|---|
| parameters | 104k | 124M | hundreds of billions or more |
| vocabulary | 22 characters | 50k BPE tokens | ~100-200k tokens |
| context | 16 | 1,024 | 100k-1M+ |
| training data | 1,692 characters | ~10B tokens | ~10-30T tokens |
| hardware / time | 1 CPU, ~5 seconds | many GPUs, days | tens of thousands of GPUs, months |

The architecture and the loss are the same. What differs is scale, data quality, and the stages that come
after pre-training (instruction tuning and preference training, week 8), which turn a text-continuation
engine into something that answers questions.

## Summary

- A language model = embeddings (+ positions) → transformer blocks → LayerNorm → linear head over the vocabulary.
- Logits are produced for every position; targets are the inputs shifted by one, so text is its own label.
- Initial loss ≈ log(vocab size); perplexity = $e^{\text{loss}}$ is the usual metric.
- Generation is autoregressive: last-position logits → pick a token → append → repeat, within the context window.
- Frontier models differ from this one in scale and post-training, not in the core mechanism.

**Read / watch next:** the FSDL LLM foundations lecture on pre-training; Umar Jamil's transformer walkthrough (online).
