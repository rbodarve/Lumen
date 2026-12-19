---
id: w11-03-post-training-preferences-and-reasoning
title: "Post-training: preferences, reinforcement learning and reasoning"
week: 11
order: 3
minutes: 50
objectives:
  - compare RLHF, Constitutional AI (RLAIF) and DPO
  - compute the DPO loss for one preference pair
  - compute group-relative advantages (GRPO) and see why all-wrong groups teach nothing
  - describe the recipe of a reasoning model (SFT warm-up, then RL on verifiable rewards)
  - name three ways to spend or save test-time compute
sources:
  - {id: tb-toward-safer-more-helpful-models, scope: "Whole post (Constitutional AI)"}
  - {id: tb-human-feedback-without-reinforcement-learning, scope: "Whole post (DPO)"}
  - {id: tb-facttune-a-method-to-fine-tune-llms-for-factual-accuracy-without-human-feedback, scope: "Whole post"}
  - {id: tb-better-reward-models-for-robots, scope: "Whole post (RoboReward)"}
  - {id: tb-how-deepseek-r1-and-kimi-k1-5-use-reinforcement-learning-to-improve-reasoning, scope: "Whole post"}
  - {id: tb-microsoft-unveils-training-details-for-phi-4-reasoning-phi-4-reasoning-plus-and-phi-4-mini-reasoning, scope: "Whole post"}
  - {id: tb-researchers-fine-tune-llm-for-reasoning-with-only-1-000-examples, scope: "Whole post (s1)"}
  - {id: tb-reinforcement-learning-with-hints, scope: "Whole post (POPE)"}
  - {id: tb-new-technique-auto-selects-training-examples-to-speed-up-fine-tuning, scope: "Whole post (GAIN-RL)"}
  - {id: tb-researchers-fine-tune-models-to-search-their-own-parameters-to-boost-recall, scope: "Whole post (SSRL)"}
  - {id: tb-canadian-researchers-find-capping-context-helps-models-better-retrieve-data, scope: "Whole post (Delethink)"}
  - {id: tb-meta-introduces-chain-of-continuous-thought-coconut-to-improve-next-token-prediction, scope: "Whole post (Coconut)"}
verified: false
---
# Post-training: preferences, reinforcement learning and reasoning

Supervised fine-tuning (lesson 2) shows the model good answers. Post-training goes further: it tells the model which of its *own*
answers are better. There are two families. **Preference learning** uses judgements ("A is better than B"). **Reinforcement learning on
verifiable rewards** uses checks ("the answer is 42: correct"). The second family made today's reasoning models.

## Learning from preferences

**RLHF** has three steps: people compare pairs of responses; a **reward model** learns to predict their choice; the LLM is trained with
reinforcement learning to get high rewards, with a penalty for drifting far from the starting model. People are the costly part.

**Constitutional AI** (Anthropic) replaces most of the people with a written list of principles. In the supervised stage, the model
critiques and revises its own answers by the principles. In the RL stage, an AI labels which of two responses better follows them, and
those labels train the reward model: **RL from AI feedback (RLAIF)**. In human ratings for harmlessness, the result scored about +120
Elo, against about 0 for an RLHF model trained to be helpful and harmless (tb-toward-safer-more-helpful-models).

**DPO** removes the reward model and the RL loop (tb-human-feedback-without-reinforcement-learning). It trains the model directly to
raise the probability of the preferred response $y_w$ and lower that of the rejected response $y_l$, *relative to a frozen reference
model* $\pi_{\text{ref}}$:

$$\mathcal{L}_{\text{DPO}} = -\log \sigma\!\Big(\beta \big[\underbrace{(\log \pi_\theta(y_w) - \log \pi_{\text{ref}}(y_w))}_{\text{gain on the winner}} - \underbrace{(\log \pi_\theta(y_l) - \log \pi_{\text{ref}}(y_l))}_{\text{gain on the loser}}\big]\Big)$$

- The loss is $\log 2 \approx 0.693$ when the model equals the reference, and falls as the winner gains more than the loser.
- Only the **change** from the reference counts. A response that the reference already liked gets no credit for that.
- $\beta$ sets how strongly the loss pushes. A larger $\beta$ means a stronger implicit penalty for drifting from the reference, so
  the model stays **closer** to it.

The pairs need not come from people. **FactTune** scored the claims in generated biographies with automatic factuality checks, turned
higher- and lower-scoring responses into pairs, and trained LLaMA-7B with DPO. Claims judged factual rose from 58% to 85%
(tb-facttune-a-method-to-fine-tune-llms-for-factual-accuracy-without-human-feedback).

A reward model can only learn what its data shows. Robot datasets hold mostly successes. **RoboReward** made failures by relabelling
(the video shows "spoon in the pot", the new command says "spoon by the pot") and by trimming videos into unfinished attempts. Its
reward models then beat larger general models at scoring robot progress (tb-better-reward-models-for-robots).

## Reinforcement learning on verifiable rewards

For maths, code and many science questions, a program can check the final answer. No reward model is needed: the reward is 1 for a
correct answer and 0 otherwise. The model writes a long chain of thought, and only the end is graded, so it is free to plan, try, check
and backtrack on the way (tb-how-deepseek-r1-and-kimi-k1-5-use-reinforcement-learning-to-improve-reasoning).

**GRPO**, the algorithm used by DeepSeek, samples a **group** of $G$ answers to the same prompt and scores each against its own group:

$$A_i = \frac{r_i - \operatorname{mean}(r_1, \dots, r_G)}{\operatorname{std}(r_1, \dots, r_G)}$$

Answers better than their group's average are made more likely, worse ones less likely. The group replaces the value network of older
RL methods. One consequence is important: **if every answer in a group gets the same reward, all advantages are 0 and the prompt
teaches nothing.** Too-easy prompts (all correct) and too-hard prompts (all wrong) are wasted.

The posts attack this waste:

- **Hints (POPE):** for hard problems, add the first steps of a known solution to some prompts. The model now sometimes succeeds, so
  the group has a signal. Qwen3-4B reached 53.1% on AIME 2025 at one try, above plain GRPO (tb-reinforcement-learning-with-hints).
- **Ordering (GAIN-RL):** a signal inside the model predicts which examples will give large gradient updates. Training on those first
  reached plain GRPO's 200-epoch result in 70 to 80 epochs, about 2.5 times faster
  (tb-new-technique-auto-selects-training-examples-to-speed-up-fine-tuning).

## The recipe of a reasoning model

1. **Pure RL can work but is rough.** DeepSeek-R1-Zero, trained by RL alone, learned to double-check its answers, but it also mixed
   languages in its output.
2. **SFT warm-up, then RL.** DeepSeek-R1 and Kimi k1.5 first fine-tuned on a small set of long chain-of-thought examples, then ran
   RL. Kimi then added a second RL round that rewarded shorter answers, because long reasoning is expensive.
3. **Distil, then RL.** Microsoft's Phi-4-reasoning was fine-tuned on curated outputs of o3-mini; Phi-4-reasoning-plus added RL on
   maths; Phi-4-mini-reasoning went through SFT, then DPO, then RL
   (tb-microsoft-unveils-training-details-for-phi-4-reasoning-phi-4-reasoning-plus-and-phi-4-mini-reasoning).

How little data does the warm-up need? **s1** fine-tuned on only 1,000 curated examples. It also controlled its thinking time with
**budget forcing**: when the model tried to stop, the word "Wait" was appended, and it went on reasoning. On AIME 2024, accuracy rose
from 50.0% to 53.3% with two forced continuations and 56.7% with four
(tb-researchers-fine-tune-llm-for-reasoning-with-only-1-000-examples).

## Spending and saving test-time compute

Longer reasoning helps, but attention cost grows with the square of the context. Three answers from the posts:

| Method | Idea | Result |
|---|---|---|
| Delethink | reason in chunks of fixed size; carry over only the latest thoughts | cost grows linearly, not quadratically, with thinking length; matched GRPO at a 24,000-token budget |
| Coconut | think in hidden vectors instead of words, fed straight back as input | 99.8% on ProntoQA with 9 vectors, against 98.8% with 92.5 tokens for GPT-2 |
| SSRL | RL that teaches the model to "search" its own weights, as if querying the web | beat several search-engine baselines on question answering |

(Sources: tb-canadian-researchers-find-capping-context-helps-models-better-retrieve-data,
tb-meta-introduces-chain-of-continuous-thought-coconut-to-improve-next-token-prediction,
tb-researchers-fine-tune-models-to-search-their-own-parameters-to-boost-recall.) SSRL starts from an observation worth remembering: a
model asked 1,000 times often finds a correct answer it rarely gives at first. The knowledge is in the weights; post-training
teaches the model to use it.

## Summary

- RLHF: human pairs, reward model, RL. Constitutional AI: principles and AI labels (RLAIF). DPO: no reward model, a classification-like
  loss on pairs, relative to a reference model.
- In DPO only the change from the reference counts, and a larger $\beta$ keeps the model closer to it.
- Verifiable rewards grade only the final answer. GRPO scores each answer against its group; equal rewards give zero advantage.
- Reasoning models: a small SFT warm-up on long chains of thought, then RL; sometimes a round that shortens answers.
- Test-time compute can be forced ("Wait"), bounded (Delethink) or moved into vectors (Coconut).
