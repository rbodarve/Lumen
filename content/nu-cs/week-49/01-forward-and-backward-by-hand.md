---
id: w49-01-forward-and-backward-by-hand
title: "Exercises 1A, 1B and 2: forward and backward passes by hand"
week: 49
order: 1
minutes: 30
objectives:
  - compute every value in exercise 1A's ReLU network and exercise 1B's sigmoid network
  - read the weight indices of exercise 1B's diagram correctly
  - explain what a ReLU on the output does to the prediction and its gradient
  - derive exercise 2's two derivatives and check them numerically
sources:
  - {id: nu-ccdeplrl, scope: "Exercises (CCDEPLRL_EXERCISES-main)/exercise1/Exercise1A.pdf (diagram: one input, two hidden neurons, one output; weights, biases, ReLU everywhere; table z1, z2, z3, h1, h2, p̂); exercise1/Exercise 1B.pdf (diagram: three inputs, two hidden, two outputs; weights w11-w52; sigmoid everywhere); exercise2/EXERCISE 2.pdf (diagram: softplus hidden neurons, loss Σ (y_i − p̂_i)² over n = 3, derivatives with respect to w4 and b2). Week 2 and Week 4 copies are byte-identical."}
verified: false
---
# Exercises 1A, 1B and 2: forward and backward passes by hand

The course's first three exercises are pen-and-paper drills: two forward passes and one derivative. Weeks 39–41 taught the method. This lesson works all three, points out where the sheets are ambiguous, and checks the answers in code.

## Exercise 1A: a ReLU network

One input x1 = 2 feeds two hidden neurons, which feed one output. Every neuron uses ReLU, h = max(0, z).

| value | computation | result |
|---|---|---|
| z1 | 1.70·2 − 0.85 | 2.55 |
| z2 | 12.6·2 + 0.00 | 25.2 |
| h1, h2 | both positive, so unchanged | 2.55, 25.2 |
| z3 | −40.8·2.55 + 2.70·25.2 − 16 | −52 |
| p̂ | max(0, −52) | 0 |

The output ReLU decides the answer. Without it, the network would output −52. With it, every negative z3 becomes 0. The derivative of ReLU at a negative input is 0, so for this input no gradient reaches any weight: a training step on it changes nothing. Trying other inputs shows how narrow the window is: z3 is −16 at x = 0, 1.01 at x = 0.5 and −16.66 at x = 1. A regression network usually leaves its output neuron linear for this reason (week 38, lesson 4).

## Exercise 1B: a sigmoid network

Three inputs (10, 30, 20) feed two hidden neurons z1, z2, which feed two outputs z3, z4. Every neuron uses the sigmoid σ.

**Reading the indices.** In the diagram, w_ij runs from input i to hidden neuron j: w12 goes from x1 to z2. The second layer numbers the hidden neurons as 4 and 5: w41 goes from z1 to z3, w42 from z1 to z4, w51 from z2 to z3 and w52 from z2 to z4. So the hidden neurons are "z1, z2" in one layer and "4, 5" in the next.

**Missing biases.** The sheet says "given the inputs, weights and biases", but it lists no biases. The values below take every bias as 0.

| value | computation | result |
|---|---|---|
| z1 | 0.2·10 − 0.1·30 + 0.4·20 | 7 |
| z2 | 0.7·10 − 1.2·30 + 1.2·20 | −5 |
| h1 = σ(z1) | | 0.99909 |
| h2 = σ(z2) | | 0.00669 |
| z3 | 1.1·h1 + 0.1·h2 | 1.09967 |
| z4 | 3.1·h1 + 1.7·h2 | 3.10855 |
| p̂1 = σ(z3) | | 0.7502 |
| p̂2 = σ(z4) | | 0.9572 |

Two observations:

- The unscaled inputs push h1 to 0.999 and h2 to 0.007, both near the flat ends of the sigmoid, where its gradient is tiny (week 38, lesson 5). Scaling the inputs first avoids this.
- p̂1 + p̂2 = 1.71. Two sigmoids give two independent yes/no probabilities. If the outputs mean "class 1 or class 2", a softmax over (z3, z4) is the right head: it gives 0.118 and 0.882 (week 38, lesson 6).

## Exercise 2: two derivatives

One input x_i feeds two hidden neurons with the **softplus** activation h = ln(1 + e^z). The output has no activation:

p̂_i = w3·h1,i + w4·h2,i + b3, with z1,i = w1·x_i + b1 and z2,i = w2·x_i + b2.

The loss is the sum of squared errors over n = 3 points, Σ (y_i − p̂_i)². The derivative of softplus is the sigmoid: d/dz ln(1 + e^z) = e^z/(1 + e^z) = σ(z).

By the chain rule (week 40, lesson 4):

- d loss/d w4 = Σ_i −2(y_i − p̂_i) · h2,i
- d loss/d b2 = Σ_i −2(y_i − p̂_i) · w4 · σ(z2,i)

The first path is short: w4 multiplies h2 directly. The second goes back through the output weight w4 and the softplus of neuron 2. The sheet gives no data, so it expects these formulas.

To check them, take x = (0, 0.5, 1), y = (0, 1, 0), w1 = 2, w2 = −1, w3 = 1.5, w4 = −0.5, b1 = 0, b2 = 0.5 and b3 = 0.1. The formulas give d loss/d w4 = 5.1693 and d loss/d b2 = −1.9207. Nudging each parameter by ±10⁻⁶ and measuring the change in loss gives the same numbers to 9 digits. This **numerical gradient check** is how you test any hand-derived gradient.

## What to keep

- Work layer by layer: z = weighted sum plus bias, then h = activation(z).
- A ReLU on the output clips negative predictions to 0 and blocks their gradient; regression outputs are usually linear.
- Two sigmoids are two independent probabilities; use a softmax when exactly one class is true.
- Softplus′ = sigmoid. Check a hand-derived gradient against a central difference.
