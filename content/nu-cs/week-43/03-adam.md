---
id: w43-03-adam
title: Adam, the update rule behind optimizer="adam"
week: 43
order: 3
minutes: 30
objectives:
  - write Adam's four update lines and say what each moment estimates
  - explain bias correction and compute Adam's first step for any gradient
  - show on a badly scaled loss why a per-parameter step size helps
  - correct three claims in the deck
sources:
  - {id: nu-ccdeplrl, scope: "5 - Deep Sequence Modeling/Adaptive Moment Estimation.pdf (loss and optimisation, blindfolded hiker, list of optimisers from gradient descent to Adam, Adam = decaying averages of past gradients and past squared gradients, claims about Adam's speed)"}
  - {id: nu-ccdeplrl, scope: "4 - What Computers See/python_implementation (every model compiles with optimizer='adam')"}
verified: false
---
# Adam, the update rule behind optimizer="adam"

Every notebook so far compiles with `optimizer="adam"`. The Adam deck explains what that string means. Its formula slides show only the bias correction and the final update; the slide that introduces the two running averages ends with "similar to momentum:" and no formula. This lesson writes out all four lines. Adam was published by Kingma and Ba in 2015.

## From SGD to Adam

SGD moves each weight by the same multiple of its gradient: w ← w − η·g. The deck's list of optimisers adds two ideas on top of SGD, and Adam combines them.

1. **Momentum** keeps a running average of past gradients. Steps that point the same way add up; steps that flip sign cancel.
2. **RMSprop** (and AdaDelta, which the deck names) keeps a running average of past *squared* gradients. Dividing by its square root gives each weight its own step size.

## The four lines

For step t = 1, 2, … with gradient g:

```text
m ← β1·m + (1 − β1)·g          first moment: running mean of g
v ← β2·v + (1 − β2)·g²         second moment: running mean of g²
m̂ = m / (1 − β1^t),  v̂ = v / (1 − β2^t)     bias correction
w ← w − η · m̂ / (√v̂ + ε)
```

The common defaults are η = 0.001, β1 = 0.9 and β2 = 0.999. Keras uses ε = 1e−7; the paper and PyTorch use 1e−8. m and v start at 0.

## Why the bias correction

Because m and v start at 0, their early values are too small. After step 1, m = 0.1·g and v = 0.001·g². Dividing by 1 − β^t undoes exactly this, so m̂ = g and v̂ = g². The first step is then η·g/|g| = η: it has the size of the learning rate, whatever the size of the gradient. A gradient of 1000 and a gradient of 0.001 both give a first step of 0.001.

Without the correction, the first step is not smaller but larger: 0.1/√0.001 ≈ 3.16 times η. The v estimate is more biased than the m estimate, because β2 is closer to 1.

## Why per-parameter steps help

Take the loss f = ½(100x² + y²), which is steep in x and flat in y. Plain gradient descent on this loss diverges in x if η > 2/100 = 0.02. At η = 0.019, y shrinks by only 1.9% per step, and after 100 steps f is still 0.011. Adam divides each gradient by its own running size, so x and y move at similar speeds. With η = 0.1, Adam reaches f ≈ 0.0004 after 100 steps.

## Three claims to correct

- **"It's impossible to know which direction to go in."** The hiker can feel the slope under her feet. That is the gradient: it gives the local downhill direction. What she cannot see is the whole mountain, so she cannot know where the lowest valley is.
- **Adam "rectifies every problem" of other optimisers.** No optimiser does. Adam can still need a tuned learning rate, and in some image tasks well-tuned SGD with momentum generalises better.
- **The outline promises "Building a basic Sentiment Model".** The deck contains no such part. Sentiment models come in this week's notebooks.

## Summary

- m: running mean of gradients (momentum); v: running mean of squared gradients (per-weight scale).
- Bias correction makes Adam's first step equal to η, whatever the gradient's size.
- Per-parameter steps help when the loss is much steeper in some directions than in others.
- Adam is a strong default, not a cure for every problem.
