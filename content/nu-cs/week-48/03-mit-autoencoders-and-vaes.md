---
id: w48-03-mit-autoencoders-and-vaes
title: "MIT lecture 4: autoencoders and VAEs, checked"
week: 48
order: 3
minutes: 35
objectives:
  - explain how an autoencoder learns a compressed code without labels
  - compute the KL term of a VAE and correct the sign on the lecture's slide
  - explain why the reparametrization trick lets gradients pass through sampling
  - compute a β-VAE loss and say what a larger β trades away
sources:
  - {id: nu-ccdeplrl, scope: "MIT Slides/6S191_MIT_DeepLearning_L4.pdf (pp.1-10 supervised vs unsupervised learning, density estimation and sample generation, debiasing and outlier detection, latent variables and Plato's cave; pp.11-18 autoencoders, reconstruction loss, 2-D vs 5-D latent space on MNIST; pp.19-31 VAEs, encoder q_φ(z|x), decoder p_θ(x|z), reconstruction plus regularization, normal prior, KL formula, continuity and completeness; pp.32-36 reparametrization z = μ + σ⊙ε; pp.37-45 latent perturbation, disentanglement, β-VAE, VAE summary)"}
verified: false
---
# MIT lecture 4: autoencoders and VAEs, checked

MIT 6.S191's fourth lecture (dated 9 January 2024) is about generative models: models that learn the data distribution, so P_model(x) ≈ P_data(x), and can then draw new samples. This lesson covers the first half, autoencoders and variational autoencoders (VAEs). It recomputes the KL term and corrects its slide.

## Learning without labels

Supervised learning maps x to a label y. Generative modelling has only x. The lecture names two uses besides making new samples:

- **debiasing**: find which kinds of faces are rare in a training set, then sample them more often;
- **outlier detection**: the lecture says that 95% of driving data is sunny, highway and straight driving. A model of the data can flag the rare 5% that a car must still handle.

Both rely on **latent variables**: hidden factors z, such as pose or lighting, that explain the observed x. The lecture's image is Plato's cave: we see only the shadows (x), not the objects that cast them (z).

## Autoencoders

An **autoencoder** has two halves:

```
x ──encoder──▶ z (few numbers) ──decoder──▶ x̂        loss = ||x − x̂||²
```

The code z has far fewer numbers than x, so the network must compress. The loss compares x̂ with x itself, so no labels are needed. The lecture's MNIST example squeezes 784 pixels into 2 or 5 numbers. The 2-D code gives blurrier reconstructions than the 5-D code: a smaller bottleneck keeps less detail.

A plain autoencoder is a poor generator. Nothing forces nearby codes to decode to similar images, so a random z may decode to noise.

## Variational autoencoders

A VAE's encoder outputs a mean μ and a standard deviation σ for each latent dimension. It then samples z from N(μ, σ²) and decodes z. The encoder is q_φ(z|x) and the decoder p_θ(x|z). The loss has two terms:

loss = reconstruction loss + D_KL(q_φ(z|x) ‖ p(z)),

with the prior p(z) = N(0, 1) in every dimension. The KL term pulls every encoding towards the same standard normal. That gives the latent space the two properties the lecture names: **continuity** (nearby z decode to similar x) and **completeness** (any z from the prior decodes to something meaningful).

## The KL slide needs a fix

For a diagonal Gaussian against N(0, 1), the KL divergence has a closed form:

D_KL = ½ Σ_j (σ_j² + μ_j² − 1 − log σ_j²).

Each term is at least 0, and it is 0 only when μ_j = 0 and σ_j = 1. Example: μ = 1, σ = 1 gives ½(1 + 1 − 1 − 0) = 0.5. And μ = 0, σ = 2 gives ½(4 − 1 − log 4) ≈ 0.807.

The slide writes −½ Σ (σ_j + μ_j² − 1 − log σ_j). If σ_j there means the variance, the bracket is right, but the leading minus sign is wrong: it makes the KL negative (−0.5 for μ = 1, σ = 1). A KL divergence is never negative. Minimizing the slide's version would push the encodings away from the prior. Most code writes the same term as −½ Σ (1 + log σ² − μ² − σ²), which is the correct formula with the minus sign moved inside.

## The reparametrization trick

Backpropagation cannot pass through a random draw: "sample z from N(μ, σ²)" has no derivative with respect to μ or σ. The trick moves the randomness into an input:

z = μ + σ ⊙ ε, with ε ~ N(0, 1).

Now z is a plain function of μ and σ, with ∂z/∂μ = 1 and ∂z/∂σ = ε. The noise ε is just another input with no parameters.

## Disentanglement and β-VAE

Perturbing one latent dimension while holding the others fixed shows what it encodes, such as head rotation or smile. Ideally each dimension controls one factor; this is **disentanglement**.

A **β-VAE** weights the KL term: loss = reconstruction + β·D_KL. With β > 1, the pull towards the independent prior is stronger, which encourages disentangled dimensions. The cost is blurrier reconstructions. The lecture's example compares β = 1 with β = 250 (Higgins et al., ICLR 2017): with β = 250, one dimension changes head rotation and leaves the smile alone.

The slide writes the β-VAE as L = E_q[log p_θ(x|z)] − β·D_KL. That is the **ELBO**, an objective to maximize. The loss you minimize is its negative: reconstruction error plus β·D_KL. Both forms describe the same model; only the sign convention differs.

## What to keep

- An autoencoder learns a compressed code by reconstructing its own input.
- A VAE encodes a distribution, and its KL term ½ Σ (σ² + μ² − 1 − log σ²) is never negative.
- z = μ + σ⊙ε makes sampling differentiable.
- β > 1 trades reconstruction quality for more disentangled latents.
