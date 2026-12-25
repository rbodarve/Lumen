---
id: w48-04-mit-gans
title: "MIT lecture 4: GANs, with the objective fixed"
week: 48
order: 4
minutes: 30
objectives:
  - describe the generator and discriminator game in one sentence each
  - correct the lecture's GAN objective, whose two terms are swapped
  - compute discriminator and generator losses from discriminator outputs
  - explain why the non-saturating generator loss trains better early on
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L4.pdf (pp.46-48 GANs, noise to generator to fake sample, discriminator; pp.49-67 1-D intuition for discriminator and generator, training diagram, global optimum; pp.68-71 the min-max objective, generating new data; pp.72-77 GANs as distribution transformers, latent interpolation, progressive growing, StyleGAN; pp.78-83 conditional GANs, pix2pix, CycleGAN, noise to manifold vs manifold to manifold; pp.84-88 speech and video transformation, summary, diffusion preview)"}
verified: false
---
# MIT lecture 4: GANs, with the objective fixed

The second half of lecture 4 covers generative adversarial networks (Goodfellow et al., 2014). Unlike a VAE, a GAN never models the density. It learns to turn random noise into samples that look real. This lesson walks through the game, fixes the objective on the slides and computes the two losses.

## The game

```
z ~ N(0, I) ──▶ generator G ──▶ fake x̂ ──┐
                                          ├──▶ discriminator D ──▶ P(real)
                    real x from data ─────┘
```

- The **discriminator** D outputs the probability that its input is real. It wants D(x) → 1 for real data and D(G(z)) → 0 for fakes.
- The **generator** G wants its fakes to fool D, so it wants D(G(z)) → 1.

The lecture's 1-D slides show the dynamic. D first learns a boundary between the real points and the fake points. G then moves its fake points towards the real ones. They alternate until the fakes overlap the real data. At the global optimum, G reproduces the data distribution and D outputs 0.5 everywhere: it can only guess.

## The objective on the slides is swapped

The correct objective is

min_G max_D  E_x[log D(x)] + E_z[log(1 − D(G(z)))].

D maximizes it: log D(x) is largest when D(x) = 1, and log(1 − D(G(z))) is largest when D(G(z)) = 0. G can only change the second term, and minimizes it by pushing D(G(z)) up.

The slides write E[log D(G(z)) + log(1 − D(x))] and label the first term "fake" and the second "real". The two terms are swapped. Take D(x) = 0.9 and D(G(z)) = 0.1, a discriminator that is doing well. The correct value is log 0.9 + log 0.9 ≈ −0.21, close to its maximum of 0. The slides' expression gives log 0.1 + log 0.1 ≈ −4.61. A D that maximized the slides' version would learn to call fakes real and real data fake.

At the optimum, D = 0.5 everywhere, and the value is 2·log 0.5 = −log 4 ≈ −1.386. For a fixed G, the best discriminator is D*(x) = p_data(x) / (p_data(x) + p_G(x)). Where real data is three times as dense as fakes, D* = 0.75.

## The two losses in code

Frameworks minimize, so both players get a loss. With binary cross-entropy (week 47, lesson 4):

- discriminator loss = −[log D(x) + log(1 − D(G(z)))], averaged over the batch. For D(x) = 0.9 and D(G(z)) = 0.1 it is 0.211.
- generator loss = −log D(G(z)). For D(G(z)) = 0.1 it is 2.303.

The generator loss is not simply the negative of the discriminator's term. The min-max form tells G to minimize log(1 − D(G(z))). Early in training, D rejects fakes easily, so D(G(z)) is near 0. There, log(1 − D) is flat. With D = σ(l) for a logit l, its gradient with respect to l is −D(G(z)), only −0.01 when D(G(z)) = 0.01. The **non-saturating** loss −log D(G(z)) has gradient D(G(z)) − 1 = −0.99 at the same point. Both push D(G(z)) up, but the second gives G a strong signal exactly when it is losing. Goodfellow et al. proposed it in the original paper; the lecture shows only the min-max form.

## What GANs are used for

- **Distribution transformers.** G maps simple noise to the data manifold. Walking in a straight line between two z values gives a smooth morph between two images; the lecture shows BigGAN morphing a black swan into a robin (Brock et al., 2019).
- **Progressive growing** trains at 4×4 first and adds layers up to 1024×1024 (Karras et al., 2018); StyleGAN builds on it.
- **Conditional GANs** (Mirza and Osindero, 2014) give both G and D a label c, so you choose what to generate.
- **pix2pix** (Isola et al., 2017) is conditioned on an image: labels to street scene, map to aerial photo. Its discriminator judges (input, output) pairs, so it needs paired training data.
- **CycleGAN** (Zhu et al., 2017) needs no pairs. It trains G: X → Y and F: Y → X with a discriminator on each side. The slide omits the part that makes this work: the **cycle-consistency loss** ‖F(G(x)) − x‖₁ + ‖G(F(y)) − y‖₁. Without it, G could map every horse photo to the same convincing zebra.

The lecture also shows speech conversion on spectrograms and a deepfake video. The same tool that translates styles can impersonate a real person, which is why consent and labelling matter. Lecture 6 continues with diffusion models.

## What to keep

- D maximizes E[log D(x)] + E[log(1 − D(G(z)))]; G minimizes it. The slides swap the two terms.
- At the optimum, D = 0.5 everywhere and the value is −log 4.
- Train G with −log D(G(z)): same goal, much larger gradient when D is winning.
- CycleGAN works without pairs only because of its cycle-consistency loss.
