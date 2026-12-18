---
id: w05-08-optimizers
title: "Faster training: mini-batches, momentum and Adam"
week: 5
order: 8
minutes: 50
objectives:
  - choose between batch, mini-batch and stochastic gradient descent
  - compute an exponentially weighted average with bias correction
  - write the update rules of momentum, RMSprop and Adam
  - choose a learning-rate schedule
sources:
  - {id: dlai-slides-dls, scope: "C2_W2.pdf p. 2-8 (mini-batch gradient descent), p. 12-17 (exponentially weighted averages, bias correction), p. 18-25 (momentum, RMSprop, Adam), p. 26-32 (learning rate decay, local optima)"}
verified: false
---
# Faster training: mini-batches, momentum and Adam

Plain gradient descent has two weak points. It looks at **all** examples before each step, and it follows only the gradient of the
moment. This lesson fixes both. The result is Adam, the optimizer that most networks use today.

## Mini-batches

**Batch** gradient descent computes the gradient on all $m$ examples, then takes one step. With 5 million examples, the network sees
5 million examples per step.

**Mini-batch** gradient descent cuts the training set into small pieces, for example of 64 or 512 examples. It takes one step per
piece. One pass through all pieces is one **epoch**. With 5 million examples and pieces of 1,000, one epoch gives 5,000 steps instead
of 1.

| Size of the piece | Name | Each step | Trade-off |
|---|---|---|---|
| $m$ | batch | exact gradient, slow | too slow for large $m$ |
| 1 | stochastic | very noisy, fast | loses the speed of vectorization |
| between | mini-batch | noisy, fast | the usual choice |

The slides give practical rules (C2_W2.pdf p. 8):

- For a small training set (about 2,000 examples or fewer), batch gradient descent is fine.
- Otherwise, use sizes such as 64, 128, 256 or 512. Powers of 2 are a habit that sometimes suits the hardware.
- A mini-batch must fit into the memory of the GPU or CPU.
- Shuffle the examples before you cut them into pieces. Otherwise each piece can hold only one class, for example.

The cost now goes down with noise, because each step sees other examples. A cost that goes down **on average** is fine.

## Exponentially weighted averages

The next tools need a running average:

$$v_t = \beta\, v_{t-1} + (1 - \beta)\, \theta_t, \qquad v_0 = 0$$

Each new value $\theta_t$ gets the weight $1 - \beta$. The older values fade by the factor $\beta$ per step. Roughly, $v_t$ averages
the last $1 / (1 - \beta)$ values: 10 values for $\beta = 0.9$, 50 values for $\beta = 0.98$. A larger $\beta$ gives a smoother
average, which reacts later to changes.

**Bias correction.** Because $v_0 = 0$, the first averages are too small. Take daily temperatures 40, 49, 45, ... and $\beta = 0.98$.
Then $v_1 = 0.02 \cdot 40 = 0.8$, a useless estimate. Divide by $1 - \beta^t$:

| Day $t$ | Temperature | $v_t$ | $v_t / (1 - 0.98^t)$ |
|---|---|---|---|
| 1 | 40 | 0.80 | 40.0 |
| 2 | 49 | 1.76 | 44.5 |
| 3 | 45 | 2.63 | 44.7 |

As $t$ grows, $\beta^t$ goes to 0 and the correction disappears.

## Momentum

In a long, narrow valley of the cost, the gradient points mostly **across** the valley. Gradient descent zigzags from wall to wall,
and a larger learning rate makes the zigzag diverge.

Momentum takes the step along the **average** of the recent gradients:

$$v_{dW} = \beta\, v_{dW} + (1 - \beta)\, dW \qquad W \leftarrow W - \alpha\, v_{dW}$$

(and the same for $b$). The zigzag parts point in opposite directions, so they cancel in the average. The parts along the valley point
the same way, so they add up. $\beta = 0.9$ works well in most cases.

Some books and PyTorch leave out the factor $1 - \beta$: they use $v = \beta v + dW$. This changes only the scale of $v$. PyTorch's
`SGD(lr=0.01, momentum=0.9)` takes exactly the steps of the formula above with $\alpha = 0.1$. So if you copy a learning rate from one
form to the other, multiply or divide by 10.

## RMSprop

RMSprop gives each parameter its own step size. It keeps an average of the **squared** gradients:

$$S_{dW} = \beta_2\, S_{dW} + (1 - \beta_2)\, dW^2 \qquad W \leftarrow W - \alpha\, \frac{dW}{\sqrt{S_{dW}} + \varepsilon}$$

The square is taken element by element. A parameter with large gradients is divided by a large number, and a parameter with small
gradients by a small number. This damps the direction that zigzags and speeds up the slow one. $\varepsilon$, for example $10^{-8}$,
only prevents a division by zero.

## Adam

Adam combines momentum and RMSprop, with bias correction for both averages. On step $t$:

$$v = \beta_1 v + (1 - \beta_1)\, dW \qquad S = \beta_2 S + (1 - \beta_2)\, dW^2$$
$$\hat{v} = \frac{v}{1 - \beta_1^t} \qquad \hat{S} = \frac{S}{1 - \beta_2^t} \qquad
W \leftarrow W - \alpha\, \frac{\hat{v}}{\sqrt{\hat{S}} + \varepsilon}$$

The usual values are $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\varepsilon = 10^{-8}$. Only $\alpha$ usually needs tuning. These formulas
give exactly the steps of `torch.optim.Adam`.

On the first step, $\hat{v} = dW$ and $\hat{S} = dW^2$. So each parameter moves by about $\alpha$, whatever the size of its gradient.
A gradient of 1000 and a gradient of 0.001 give the same step. Adam's steps are measured in units of $\alpha$, not in units of the
gradient.

## A comparison

The cost $J = \tfrac{1}{2}(100\, w_1^2 + w_2^2)$ is a narrow valley: 100 times steeper across than along. Start at $(1, 1)$ and count
the steps until $J < 10^{-6}$:

| Optimizer | Learning rate | Steps |
|---|---|---|
| gradient descent | 0.019 (0.021 diverges) | 343 |
| momentum, $\beta = 0.9$ | 0.05 | 112 |
| Adam | 0.1 | 82 |

Gradient descent cannot go above $\alpha = 0.02$, because the steep direction then diverges. The flat direction then needs hundreds of
steps. Momentum and Adam take larger steps along the valley. This is one small problem, so do not read the exact numbers as a ranking.

Today the common default is **AdamW**: Adam with weight decay that is applied to the weights directly, outside of the averages. It is not
the same as adding the L2 term of week 4 to the cost, because Adam would then divide that term by $\sqrt{\hat{S}}$ too.

## Learning-rate decay

Near the minimum, mini-batch noise makes the steps wander around it. A smaller learning rate late in training lets them settle.
The slides give several schedules (C2_W2.pdf p. 28-29):

- $\alpha = \alpha_0 / (1 + \text{decay rate} \cdot \text{epoch})$. With $\alpha_0 = 0.2$ and decay rate 1: 0.1, 0.067, 0.05, 0.04.
- $\alpha = 0.95^{\text{epoch}} \cdot \alpha_0$.
- a staircase: halve $\alpha$ every few epochs.

Today's large models mostly use a short **warmup** (the rate rises from near 0 over the first steps) and then a cosine curve down to a
small value. Tune the learning rate first. A schedule helps, but less.

## Local optima are rarely the problem

Pictures in two dimensions suggest that gradient descent gets stuck in bad local minima. In a space with millions of dimensions, a point
with gradient 0 is almost always a **saddle point**: the cost curves up in some directions and down in others. A true minimum needs all
directions to curve up. The real problem is the **plateau**: a long, almost flat region, where the gradient is tiny for many steps.
Momentum and Adam help to cross it (C2_W2.pdf p. 31-32).

## A note on the slides

C2_W2.pdf p. 24, the Adam slide, writes $S_{db} = \beta_2 S_{db} + (1 - \beta_2)\, db$. The square is missing. It must be
$(1 - \beta_2)\, db^2$, as for $S_{dW}$ on the same line. The same page also shows a stray line of code, `yhat = np.array(...)`. It does not
belong to the slide.

## Summary

- Mini-batch gradient descent takes one step per piece of 64 to 512 shuffled examples. One pass over all pieces is an epoch.
- $v_t = \beta v_{t-1} + (1-\beta)\theta_t$ averages about $1/(1-\beta)$ values. Divide by $1 - \beta^t$ for bias correction.
- Momentum averages the gradients. RMSprop divides by the root of the averaged squared gradients. Adam does both.
- Adam: $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\varepsilon = 10^{-8}$. Tune $\alpha$.
- Decay the learning rate late in training. Saddle points and plateaus, not local minima, slow deep networks down.
