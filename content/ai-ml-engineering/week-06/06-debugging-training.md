---
id: w06-06-debugging-training
title: "Debugging training"
week: 6
order: 6
minutes: 50
objectives:
  - "run the standard sanity checks: initial loss, overfit one batch, loss curves"
  - diagnose a learning rate that's too low, good, too high or divergent
  - recognise the silent bugs (double softmax, missing zero_grad, broadcasting shapes, wrong mode)
  - handle NaNs and exploding gradients with checks and gradient clipping
  - follow the "make it run, make it fast, make it right" order, and know why deep nets can memorise anything
sources:
  - {id: fsdl-l3-troubleshooting, scope: "3 Troubleshooting models: make it run, make it fast, make it right", page: 17}
  - {id: fsdl-l3-troubleshooting, scope: "2.3 Use memorization testing on training", page: 11}
  - {id: lilog-overfit, scope: "Deep NN can learn random noise; modern risk curve for deep learning", page: 6}
verified: true
---
# Debugging training

Ordinary code crashes when it's wrong. Training code usually doesn't: it runs, the loss goes down a little,
and the model is just worse than it should be. This lesson is a toolkit of quick checks that catch most
problems in minutes. You'll use them again when fine-tuning LLMs (week 8), where each run is far more expensive.

All numbers below come from the digits data and the 64 → 64 → 10 MLP of lesson 5.

## Check 1: the initial loss

Before any training, a classifier should be guessing uniformly, so its cross-entropy should be about
$\log C$: $\log 10 = 2.303$ for digits (the fresh model gives 2.307). A much larger initial loss means the
initial logits are too big (a bad initialisation or an unscaled input); a much smaller one suggests a bug in
the loss, or a model whose weights are already trained.

## Check 2: overfit one batch

Take a single batch of 32 examples and train on it alone. A working model and loop should drive the loss to
nearly zero: here it reaches 0.0005 in 200 AdamW steps. This is FSDL's **memorisation test**. If it fails, no
amount of data or tuning will help; there's a bug. It catches the silent bugs below:

| Bug | Symptom on one batch (200 steps) |
|---|---|
| none | loss 0.0005 |
| `nn.Softmax` added at the end of the model, with `CrossEntropyLoss` | stuck around 1.49 |
| `opt.zero_grad()` forgotten (gradients pile up) | stuck around 1.54 |

## Check 3: loss curves and the learning rate

Plot training and validation loss every epoch (week 3's plotting, week 5's diagnostics). The learning rate is
the first suspect. Full-batch SGD for 200 steps on digits:

| Learning rate | Final training loss | Reading |
|---|---|---|
| 0.0001 | 2.31 | barely moved: too low |
| 0.1 | 0.46 | learning steadily |
| 1.0 | 0.058 | fast, still stable |
| 10 | 2.30 | stuck at guessing: the huge first steps "killed" the ReLUs (their inputs are always negative, so their gradient is always 0) |
| 100 | tens (varies run to run) | **diverged**: the loss exploded, and the trajectory is chaotic, so the exact number isn't reproducible |

Search on a log scale (0.0001, 0.001, 0.01, ...); the best value is usually a bit below the largest one that's
still stable. For AdamW, 1e-3 is a sensible first try.

## The silent-bug checklist

- **Shapes that broadcast.** `nn.MSELoss()(pred, target)` with `pred` of shape `(n, 1)` and `target` of shape `(n,)`
  broadcasts to `(n, n)`: every prediction is compared with every target. PyTorch only warns ("target size ...
  different to the input size"). Assert shapes, e.g. `assert pred.shape == target.shape`. FSDL lists shape errors
  first among the bugs that stop a model from running; annotating expected shapes in comments helps.
- **Wrong mode.** Evaluating in `train()` mode (dropout still active) or training in `eval()` mode.
- **Wrong labels dtype or meaning.** CrossEntropyLoss wants int64 class indices; BCEWithLogitsLoss wants float 0/1.
- **Data problems.** Look at a few batches *as the model sees them* (after preprocessing): are images and labels
  still paired? Were inputs scaled? Leakage between splits (week 5)?
- **Gradients not flowing.** After `backward()`, check that every parameter has a non-zero `.grad`. A `None` means
  the layer isn't connected to the loss. A layer kept in a plain list (lesson 4) is different: it does get a gradient, but it's missing from
  `model.parameters()`, so the optimiser never updates it. Count the parameters to catch that.

## NaNs and exploding gradients

When the loss becomes `nan` or `inf`, the cause is usually a learning rate that's too high, a `log(0)` or division
by zero in custom code, or an exploding gradient. Tools:

- `torch.isfinite(loss)`: stop and investigate on the first bad step, rather than 1,000 steps later.
- **Gradient clipping:** `torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)` between `backward()` and
  `step()`. It rescales the gradients when their overall norm exceeds the limit, and returns the norm, which is
  worth logging. Clipping at 1.0 is a common choice in LLM training.
- FSDL's tip: if switching to float64 makes the NaNs disappear, it's a numerical precision problem.

## Make it run, make it fast, make it right

FSDL's order for troubleshooting a model:

1. **Make it run:** fix shape errors, out-of-memory errors (smaller batch, lower precision) and NaNs.
2. **Make it fast:** profile before optimising. The bottleneck is often data loading, not the model.
3. **Make it right:** improve results by scaling data and model, and by starting from proven architectures and
   hyperparameters (in 2026, usually a pretrained model to fine-tune) rather than inventing your own.

## Why deep networks can memorise anything

Overfitting one batch works *because* neural networks are extremely flexible. A widely cited experiment
(covered in Lilian Weng's post) trained standard image networks on data with **randomly shuffled labels**:
they still reached 100% training accuracy, by pure memorisation. The same happens here: a 64 → 256 → 10 MLP
fits 200 digits with random labels perfectly. So training accuracy proves nothing about learning; only
validation performance does (week 5 again). Yet the same networks *generalise* well on real labels, and
larger networks often generalise better still (the "double descent" curve). Why that happens is still an
active research question, and one reason the scaling of LLMs worked out.

## Summary

- Initial loss ≈ $\log C$; overfit one batch to near zero; plot loss curves every run.
- Learning rate: search on a log scale; too low barely moves, too high oscillates, kills ReLUs or diverges.
- Silent bugs: double softmax, no zero_grad, broadcasting shapes, wrong mode, wrong label dtype, unpaired data.
- NaNs: check `torch.isfinite`, lower the learning rate, clip gradient norms (log the norm).
- Make it run → fast → right; prefer proven architectures and pretrained models.
- Networks can memorise random labels, so only validation results show real learning.

**Read next:** FSDL lecture 3, sections 2.3 and 3 (troubleshooting models); Lilian Weng's "Are Deep Neural Networks Dramatically Overfitted?", sections 1-2.
