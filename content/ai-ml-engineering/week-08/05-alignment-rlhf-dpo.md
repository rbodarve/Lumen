---
id: w08-05-alignment-rlhf-dpo
title: "Alignment: RLHF and DPO"
week: 8
order: 5
minutes: 55
objectives:
  - explain why supervised fine-tuning alone doesn't produce a helpful assistant
  - describe preference data and the Bradley-Terry reward model
  - outline the RLHF loop, including the KL penalty
  - write the DPO loss and say why it removes the reward model
  - recognise reward hacking and the limits of alignment
sources:
  - {id: chip-rlhf, scope: "Whole post: RLHF, reward model, and the three phases", page: 1}
  - {id: lilog-reward-hacking, scope: "Defining reward hacking; hacking RLHF of LLMs on p.10 (optional)", page: 3}
  - {id: mllm-when-why-finetune, scope: "Direct Preference Optimization", page: 5}
verified: true
---
# Alignment: RLHF and DPO

Supervised fine-tuning (lesson 3) teaches a model to *imitate* good answers. But for most questions there's
no single right answer, only better and worse ones, and it's far easier for a person to **compare** two
answers than to write the perfect one. **Alignment** turns those comparisons into training signal. It's the
step that separates a text-continuation engine from an assistant.

## The three phases

1. **Pretraining**: predict the next token on trillions of tokens. Produces knowledge and fluency.
2. **Supervised fine-tuning (SFT)**: imitate demonstration data. Produces instruction-following and format.
3. **Preference optimisation** (RLHF or DPO): learn from comparisons. Produces helpfulness, tone, refusal
   behaviour, and reduces obvious harms.

## Preference data

The unit is a triple: a prompt $x$, a preferred response $y_w$ ("won") and a rejected one $y_l$ ("lost").
Labellers (or, increasingly, a strong model: **RLAIF**, "AI feedback", as in Constitutional AI) see two
candidates and pick one.

Comparisons are cheaper, more consistent and higher-bandwidth than writing ideal answers, but they inherit
whatever the labellers prefer, including **length bias**: people (and models) tend to pick longer,
more confident-sounding answers, so aligned models drift towards verbosity unless this is controlled.

## The reward model and Bradley-Terry

A **reward model** scores a (prompt, response) pair with a single number. It's usually the SFT model with
its output head replaced by a scalar head. Training uses the **Bradley-Terry** assumption: the probability
that $y_w$ is preferred rises with the reward gap,

$$P(y_w \succ y_l) = \sigma(r_w - r_l)$$

so the loss is $-\log \sigma(r_w - r_l)$. A gap of 1 means the model thinks the winner is preferred 73% of
the time and costs 0.31 in loss; a gap of 0 gives 50% and 0.69.

## RLHF

With a reward model, treat generation as reinforcement learning: the policy (the LLM) generates, the reward
model scores, and **PPO** updates the policy towards higher reward. Crucially, a **KL penalty** keeps the
policy close to the SFT model:

$$\text{objective} = \mathbb{E}\big[r(x, y)\big] - \beta \, \text{KL}\big(\pi_\theta \,\|\, \pi_\text{ref}\big)$$

Without it, the policy drifts into strange text that scores well with the reward model and badly with
humans: **reward hacking**. The reward model is a *proxy*, and optimising a proxy hard enough always breaks
it (Goodhart's law). Typical symptoms: endless hedging, flattery ("sycophancy"), bullet-point padding, or
confident answers to impossible questions.

RLHF works, but the machinery is heavy: three or four models in memory (policy, reference, reward, and a
value model), sensitive hyperparameters, and slow, sampling-heavy training.

## DPO: the same idea, without the RL

**Direct Preference Optimization** (2023) shows that, under Bradley-Terry, you can skip the reward model
and optimise the policy directly on preference pairs:

$$\mathcal{L}_\text{DPO} = -\log \sigma\!\Big(\beta\big[(\log \pi_\theta(y_w|x) - \log \pi_\text{ref}(y_w|x)) - (\log \pi_\theta(y_l|x) - \log \pi_\text{ref}(y_l|x))\big]\Big)$$

Read it as: raise the policy's log-probability of the preferred answer **relative to the frozen reference
model**, and lower it for the rejected one. The implicit reward is
$\beta \log \frac{\pi_\theta}{\pi_\text{ref}}$, and $\beta$ (typically 0.1-0.5) plays the KL-penalty role: a **large**
$\beta$ keeps the policy close to the reference, and a small $\beta$ lets it move further and risks degeneration. (With a large $\beta$, a small
move already makes the loss flat, so there's little push to go on.)

Sanity checks you can verify yourself (exercise 2): if the policy equals the reference, the loss is exactly
$-\log 0.5 = 0.693$. If the policy has moved the preferred response up by 2 nats relative to the reference and
the rejected one down by 2, with $\beta = 0.1$, the loss is 0.513; swap the labels and it's 0.913.

DPO needs only two models (policy and frozen reference), trains like ordinary supervised learning, and is
stable, which is why most open-model alignment uses DPO or a variant (IPO, KTO, ORPO). RLHF with PPO still
wins in some large-scale settings, and reinforcement learning returns in force for reasoning models
(lesson 6).

## What alignment doesn't fix

- **Hallucination.** Preferences reward answers that *look* right; they don't check facts. Retrieval and evaluation do.
- **Knowledge gaps.** Alignment reshapes behaviour, not knowledge.
- **Value disagreement.** "Preferred" means preferred by *those* labellers under *those* instructions. Whose preferences, and written down where, is a genuine question, and the reason for published model specs and constitutions.
- **Robustness.** Aligned models can still be jailbroken; alignment lowers the rate, it doesn't close the door.

## Summary

- Pretraining → SFT → preference optimisation; comparisons are easier to collect than ideal answers.
- Reward model: $P(y_w \succ y_l) = \sigma(r_w - r_l)$, loss $-\log\sigma(r_w - r_l)$.
- RLHF = PPO against the reward model, with a KL penalty to the SFT reference to limit reward hacking.
- DPO optimises preferences directly with a frozen reference; a larger $\beta$ keeps the policy closer to it; equal-to-reference gives loss 0.693.
- Watch for length bias, sycophancy and other reward hacks; alignment doesn't fix hallucination or knowledge.

**Read next:** Chip Huyen's RLHF post; Lilian Weng on reward hacking (optional); the Mastering LLMs notes on DPO.
