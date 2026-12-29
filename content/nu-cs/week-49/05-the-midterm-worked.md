---
id: w49-05-the-midterm-worked
title: "The midterm worked, and what the project rubric asks for"
week: 49
order: 5
minutes: 35
objectives:
  - compute the midterm network's forward pass and total loss with the correct sigmoid
  - derive every gradient the midterm asks for, including the factor 2 from a loss without ½
  - apply one gradient step at learning rate 0.5 and confirm the loss falls
  - map the project draft's plan against the rubric's required items
sources:
  - {id: nu-ccdeplrl, scope: "Week 7/Exam_CCDEPLRL_Midterm_Questions.pdf (diagram: two inputs, two sigmoid hidden neurons, two sigmoid outputs, weights w1-w8, shared biases b1 and b2; values; loss (y − p̂)² per output; part 1 forward table, part 2 derivatives, part 3 one update at learning rate 0.5); Week 9/CCDEPLRL_Project_Draft.pdf (planned CNN + LSTM design, datasets and metrics); Final Project (Violence Detection)/Requirements/Rubric_CCDEPLRL_ProjectSpecifications.pdf (required work, paper sections, grading criteria)."}
verified: false
---
# The midterm worked, and what the project rubric asks for

The midterm is one backpropagation problem in three parts: forward pass, gradients, one update. Weeks 40 and 41 taught every step; the two-output network in week 40, lesson 5 is the closest model. This lesson works the whole exam, flags two traps on the sheet, and then reads the project draft against the rubric.

## The network

```
x1 ──w1──▶ h1 ──w5──▶ p̂1        h1 = σ(w1·x1 + w3·x2 + b1)
   ╲w2  ╱w3   ╲w6  ╱w7           h2 = σ(w2·x1 + w4·x2 + b1)
x2 ──w4──▶ h2 ──w8──▶ p̂2        p̂1 = σ(w5·h1 + w7·h2 + b2)
                                  p̂2 = σ(w6·h1 + w8·h2 + b2)
```

Read the indices from the sheet's arrows, not from habit. Weight w2 goes from x1 to h2, and w3 goes from x2 to h1. Weight w6 goes from h1 to p̂2, and w7 goes from h2 to p̂1. A widely copied online version of this problem uses the same numbers with a different wiring. Its answers do not fit this sheet.

Values: w1…w8 = 0.15, 0.20, 0.25, 0.30, 0.40, 0.45, 0.50, 0.55; b1 = 0.35, b2 = 0.60; x = (0.05, 0.10); targets y = (0.01, 0.99).

**Trap 1: the sigmoid.** The sheet prints σ(z) = 1/(1 + e^z). The sigmoid is 1/(1 + e^(−z)). With the sheet's version, h1 would be 0.4055 instead of 0.5945, and every later number would be wrong. Use the standard sigmoid.

**Trap 2: no ½ in the loss.** The loss is loss_i = (y_i − p̂_i)², with total loss = loss1 + loss2. Many textbooks use ½(y − p̂)², whose derivative is (p̂ − y). Here the derivative is 2(p̂ − y).

## Part 1: forward pass

| quantity | computation | value |
|---|---|---|
| z_h1 | 0.15·0.05 + 0.25·0.10 + 0.35 | 0.3825 |
| z_h2 | 0.20·0.05 + 0.30·0.10 + 0.35 | 0.3900 |
| h1 | σ(0.3825) | 0.594476 |
| h2 | σ(0.3900) | 0.596283 |
| z3 | 0.40·h1 + 0.50·h2 + 0.60 | 1.135932 |
| z4 | 0.45·h1 + 0.55·h2 + 0.60 | 1.195470 |
| p̂1 | σ(z3) | 0.756932 |
| p̂2 | σ(z4) | 0.767718 |
| loss1 | (0.01 − 0.756932)² | 0.557907 |
| loss2 | (0.99 − 0.767718)² | 0.049409 |
| total loss | loss1 + loss2 | 0.607317 |

Almost all the loss comes from output 1, whose target is 0.01 while the network says 0.76.

## Part 2: gradients

Work backwards one layer at a time. Write δ for the gradient at a pre-activation. Each δ is "gradient at the output of the neuron" × σ′, and σ′(z) = σ(z)(1 − σ(z)).

**Output layer.**

- ∂L/∂p̂1 = 2(p̂1 − y1) = 2·0.746932 = 1.493864
- ∂L/∂p̂2 = 2(p̂2 − y2) = 2·(−0.222282) = −0.444564
- δ3 = 1.493864 · 0.756932·0.243068 = 0.274850
- δ4 = −0.444564 · 0.767718·0.232282 = −0.079278

**Output weights and bias.** Each weight's gradient is the δ of the neuron it feeds × the activation it carries.

| gradient | formula | value |
|---|---|---|
| ∂L/∂w5 | δ3·h1 | 0.163392 |
| ∂L/∂w7 | δ3·h2 | 0.163888 |
| ∂L/∂w6 | δ4·h1 | −0.047129 |
| ∂L/∂w8 | δ4·h2 | −0.047272 |
| ∂L/∂b2 | δ3 + δ4 | 0.195572 |

The bias b2 feeds both outputs, so its gradient is the sum of both δs.

**Hidden layer.** Each hidden neuron sends its signal to both outputs, so its gradient collects from both:

- ∂L/∂h1 = δ3·w5 + δ4·w6 = 0.274850·0.40 + (−0.079278)·0.45 = 0.074265
- ∂L/∂h2 = δ3·w7 + δ4·w8 = 0.274850·0.50 + (−0.079278)·0.55 = 0.093822
- δ_h1 = 0.074265 · h1(1 − h1) = 0.017903
- δ_h2 = 0.093822 · h2(1 − h2) = 0.022586
- ∂L/∂b1 = δ_h1 + δ_h2 = 0.040489
- ∂L/∂w1 = δ_h1·x1 = 0.000895

The input-layer gradients are about 180 times smaller than the output-layer gradients. Two factors cause this. Each σ′ is at most 0.25, and the inputs (0.05 and 0.10) are small. This is the vanishing-gradient effect from week 47, lesson 6, in a two-layer network.

## Part 3: one update

With learning rate 0.5, w ← w − 0.5·∂L/∂w:

| weight | old | new |
|---|---|---|
| w5 | 0.40 | 0.318304 |
| w6 | 0.45 | 0.473564 |
| w7 | 0.50 | 0.418056 |
| w8 | 0.55 | 0.573636 |

A forward pass with the new w5–w8 gives a total loss of **0.578024**, down from 0.607317. The sheet asks only for w5–w8. If you also update w1–w4, b1 and b2 in the same step, the loss falls further, to 0.557636. Write down which reading you used: an answer key may assume either one.

All gradients above match a numerical check, (L(w + h) − L(w − h)) / 2h with h = 10⁻⁶, to eight decimal places.

## The project draft and the rubric

The week 9 draft proposes a violence detector that runs a ResNet-50 on each frame and feeds the frame features to an LSTM. It plans to use the Hockey Fight and Violent-Flows datasets, with 30 frames per clip at 224×224 pixels. Training would use binary cross-entropy and Adam at learning rate 0.0001, with batch 16, dropout and early stopping. The draft has no results yet, although its abstract already says the method "demonstrates promising accuracy". Its citations are still "[?]" placeholders.

The rubric asks for more than a model. The project must use TensorFlow, include a prototype app, and come with a paper in IEEE format. The paper needs at least 5–6 pages, 2 figures and 3 references. Its "Completeness" criterion lists what the paper must report:

| rubric item | in the draft? |
|---|---|
| dataset description: features, labels, class distribution | datasets named, distribution missing |
| exploratory analysis with statistics and plots | missing |
| preprocessing steps | frame size and count only |
| model: layers, parameter count, loss, optimizer, hyperparameters | all but the parameter count |
| early stopping and dropout | planned |
| accuracy, precision, recall and F1, with comparisons between configurations | planned |
| training curves over epochs | not mentioned |
| hyperparameter tuning, with the effect of each technique | not mentioned |
| prototype | not mentioned |

A draft is allowed to be incomplete. Its value is as a checklist: every "missing" row is work for the final paper. Lesson 6 checks how many rows the final paper filled.

## Summary

- Read weight indices from the arrows; this sheet's wiring differs from the well-known version.
- Fix the sheet's sigmoid to 1/(1 + e^(−z)).
- No ½ in the loss means ∂L/∂p̂ = 2(p̂ − y).
- Shared biases collect the δs of every neuron they feed.
- One step at learning rate 0.5 on w5–w8 lowers the loss from 0.6073 to 0.5780.
- Use the rubric's Completeness list as a checklist from the draft onwards.
