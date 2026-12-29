---
id: w49-04-mit-limitations-and-new-frontiers
title: "MIT lecture 6: limitations, adversarial examples, diffusion and LLMs"
week: 49
order: 4
minutes: 35
objectives:
  - explain what the random-label experiment says about capacity and generalization
  - contrast the training update with the adversarial-example update, and compute one FGSM step
  - describe diffusion as forward noising plus learned reverse denoising, and compare linear and variance-preserving mixing
  - state the LLM training objective and the four limitations the lecture lists
sources:
  - {id: nu-ccdeplrl, scope: "Course Materials (CCDEPLRL-main)/MIT Slides/6S191_MIT_DeepLearning_L6.pdf, 81 image-only pages, dated 1/10/24: pp.10-13 universal approximation and the AI hype cycle; pp.15-21 rethinking generalization (random labels); pp.22-27 networks as function approximators; pp.29-41 failure modes (colorization bias, Autopilot crash, uncertainty, adversarial examples, the 3D-printed turtle); pp.43-45 the limitations list; pp.46-69 New Frontiers I, diffusion (noising, denoising, sampling, text-to-image, molecules, proteins); pp.70-80 New Frontiers II, LLMs (next-token prediction, emergent abilities, limitations); p.81 closing slide. Pages 1-8 are course admin."}
verified: false
---
# MIT lecture 6: limitations, adversarial examples, diffusion and LLMs

The last MIT lecture has two halves. The first half lists what deep networks cannot do well. The second half covers two "new frontiers": diffusion models and large language models. Weeks 44–48 already taught the parts these build on. This lesson adds the new ideas and corrects three places where the slides simplify too far.

## Power and its two caveats

The lecture opens with the universal approximation theorem (p.11, Hornik et al. 1989). A feedforward network with one hidden layer can approximate any continuous function to any precision. The slide adds two caveats at once:

1. The number of hidden units needed may be infeasibly large.
2. The theorem says nothing about generalization. A network that fits the training points can still fail between and beyond them.

## Random labels: fitting is not learning

Pages 15–21 summarize Zhang et al. (ICLR 2017). The experiment replaces a growing fraction of the training labels with random labels. Training accuracy stays at 100% at every level of randomization. Test accuracy falls toward chance.

The conclusion: a modern network has enough capacity to memorize any labelling. A perfect training score therefore carries no evidence that the model learned the real pattern. Only held-out data can show that. This is why every training run in this course keeps a validation set, and why lesson 6 checks how the project paper split its data.

## Inside the data and outside it

Pages 22–27 plot a network fitted to 1-D data. Near the training points the fit is good. Left of the data the curve shoots up, and right of the data it flattens out. Neither shape comes from the data. The slide asks: "How do we know when our network doesn't know?"

The failure modes on pp.29–32 are cases of this question:

- **Data bias.** A colorization network paints a pink tongue under a dog's chin. Most training dogs had their tongues out, so the network learned "dog → tongue" as a pattern.
- **Out-of-distribution input.** In the 2018 Autopilot crash (p.31), the barrier looked different from what the training data showed.
- **Uncertainty.** Safety-critical uses need the model to say how sure it is. Sparse, noisy or imbalanced data make that hard (p.32).

## Adversarial examples

Page 33 shows a temple photo classified "temple, 97%". After a small, invisible perturbation, the same model says "ostrich, 98%". Pages 34–40 explain how such a perturbation is found. The trick is to reuse the training gradient with the roles swapped:

| | changes | keeps fixed | direction |
|---|---|---|---|
| training | weights W | input x, label y | W ← W − η·∂J/∂W (lower the loss) |
| attack | input x | weights, label y | x ← x + η·∂J/∂x (raise the loss) |

The last slide frame says "fix your weights θ", while the formula above it writes W. Both letters mean the same weights.

The slide's rule is a plain gradient-ascent step. The slide cites "Goodfellow+ NIPS 2014", which is the venue of the GAN paper (week 48, lesson 4); the adversarial method comes from Goodfellow, Shlens and Szegedy (ICLR 2015). It is the **fast gradient sign method (FGSM)**: x_adv = x + ε·sign(∂J/∂x). Taking the sign moves every input value by exactly ε. The perturbation is therefore bounded per pixel, which is what keeps it invisible. A plain gradient step can move one pixel a lot and others hardly at all.

**Worked example.** Take logistic regression with w = (2, −1), b = 0, input x = (0.5, 0.5) and true label y = 1.

1. Score: z = 2·0.5 − 1·0.5 = 0.5, so p = σ(0.5) = 0.6225. The model is right.
2. For binary cross-entropy, ∂J/∂x = (p − y)·w = −0.3775·(2, −1) = (−0.755, 0.378).
3. The signs are (−1, +1). With ε = 0.3: x_adv = (0.2, 0.8).
4. New score: z = 0.4 − 0.8 = −0.4, so p = 0.401. The prediction flips to class 0.

Each input value moved by 0.3, but the decision flipped. In an image with 150,000 pixels, a tiny ε per pixel adds up the same way across all of them. Page 41 shows the attack also works in the physical world: a 3D-printed turtle that a classifier calls a rifle from most angles (Athalye et al., 2018).

## The limitations list

Page 43 collects nine limitations. Networks are:

- data hungry;
- computationally intensive;
- easily fooled by adversarial examples;
- subject to algorithmic bias;
- poor at representing uncertainty;
- uninterpretable black boxes.

They also:

- need expert knowledge to design;
- struggle to encode structure and prior knowledge;
- extrapolate badly beyond the data.

## New frontier I: diffusion models

Page 47 recalls the weaknesses of VAEs and GANs (week 48, lessons 3 and 4): mode collapse, unstable training, and samples that stay close to the training data. Both generate an image in one shot from a small latent vector. A diffusion model instead generates in many small steps (p.49).

```
forward (fixed, no learning):   image x0 ──noise──▶ x1 ──▶ ... ──▶ xT  (pure noise)
reverse (learned network):      xT ──denoise──▶ ... ──▶ x1 ──▶ x0  (new image)
```

**Forward noising** (pp.51–52). Sample a noise pattern, then mix it in step by step. The slide shows five frames: 100%, 75%, 50%, 25% and 0% image.

**Reverse denoising** (p.53). A network learns to take the image at step t and estimate the image at step t − 1. The slide asks "how can we train this network?" but does not answer. In the standard method (Ho et al., 2020), the network predicts the noise that was added, and the loss is the mean squared error between that prediction and the true noise. The forward process makes training pairs for free: take a real image, add known noise, and ask the network to recover that noise.

**Sampling** (pp.54–60). Start from fresh random noise and apply the denoiser T times. Each start point gives a different image. The frame labels are inconsistent: one frame calls the end "T0 (end)" after T−4, and the next calls it "T−5 (end)".

### Why the slide's mixing is a simplification

The slide's frames mix image and noise linearly: x_t = (1 − t)·x0 + t·ε, for t from 0 to 1. Suppose x0 and ε are independent with variance 1. Then the variance of x_t is (1 − t)² + t². At t = 0.5 this is 0.25 + 0.25 = **0.5**. The signal shrinks in the middle of the process and returns to full size only at the ends.

The method the slide cites keeps the variance at 1 for every t. It uses x_t = √(1 − t)·x0 + √t·ε, where t is the fraction of variance that comes from noise. The variance is (1 − t) + t = **1** for every t. The denoising network then sees inputs on the same scale at every step, which makes training easier. (Ho et al. write the noise fraction as 1 − ᾱ_t.)

### Applications

The lecture shows text-to-image generation from a caption (pp.63–64, Ramesh et al. 2022), 3D molecule generation (p.65), and protein design (pp.66–69). For proteins, a diffusion model denoises backbone angles into a folded structure (Wu et al. 2022). EvoDiff learns from 50 million protein sequences. A diffusion-designed protein that binds the COVID spike appears in Watson et al. (*Nature*, 2023).

## New frontier II: large language models

A large language model learns a probability distribution over text (pp.72–73). GPT stands for Generative, Pre-trained (on a large unlabelled body of text) and Transformer (the architecture).

**Training objective** (pp.74–75). Split text into tokens. Given the tokens so far, predict the next one. The loss is the cross-entropy between the predicted distribution and the actual next token. This is the shifted-target training from week 46, lesson 3, at a scale of 175 billion parameters for GPT-3.

**Emergent abilities** (pp.78–79, Wei et al. 2022). The lecture calls an ability emergent if smaller models lack it and larger models have it. The plots show accuracy flat at chance, then a sharp rise past about 10²² training FLOPs. A 2023 study (Schaeffer et al.) argued that part of this sharpness comes from all-or-nothing metrics such as exact match. With a metric that gives partial credit, many curves rise smoothly.

**Limitations** (p.80). The lecture names four:

1. **Robustness.** Typos ("Cn @uN66rN you translate ths…") can derail a model.
2. **Hallucination.** The model can be confidently wrong.
3. **Guardrails and jailbreaks.** Model-level safety rules can be bypassed.
4. **Logic and numerics.** Multi-step reasoning and arithmetic are weak.

These are the first-half limitations again. A model that is confidently wrong is poor at representing uncertainty. A typo that breaks the model is a small change to the input, like an adversarial example.

## Summary

- Capacity is not the problem. A network can memorize random labels, so only held-out data shows learning.
- Networks fit inside the data and guess outside it.
- An adversarial example is the training gradient turned on the input. FGSM moves every input value by ±ε.
- Diffusion learns to undo a fixed noising process. Variance-preserving mixing keeps every step on the same scale; the slide's linear mixing does not.
- LLMs are next-token predictors trained with cross-entropy. Their limitations repeat the first half of the lecture.
