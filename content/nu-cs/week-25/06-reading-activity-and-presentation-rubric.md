---
id: w25-06-reading-activity-and-presentation-rubric
title: "The reading activity and the research presentation: what the rubrics reward"
week: 25
order: 6
minutes: 35
objectives:
  - answer the reading activity's five questions at the level its rubric calls exemplary
  - support every claim about a paper with the paper's own evidence
  - tell data augmentation apart from anonymisation in an ethics answer
  - plan a research presentation and defence against the 100-point rubric
sources:
  - {id: nu-ccadmacl, scope: "Activities/Reading-Activity-Template-and-Rubrics-Advance-Machine-Learning.pdf and the Final version (five questions, 4-point activity rubric, score bands out of 20)"}
  - {id: nu-ccadmacl, scope: "Activities/Presentation-Rubric.pdf (content and research quality 40, presentation and defence 30, question and answer 20, overall impact 10)"}
  - {id: nu-ccadmacl, scope: "Activities/3615885.3628008.pdf (the trajectory augmentation paper, from week 24 lesson 06)"}
verified: false
---
# The reading activity and the research presentation: what the rubrics reward

Two course documents say how written and spoken work is graded. The reading activity uses one research paper; in the course folder it is the trajectory augmentation paper from week 24. The presentation rubric grades the final research defence. Knowing exactly what each rubric rewards is the cheapest way to earn the points.

## The reading activity: five questions, 20 points

| # | Question (paraphrased) | Rubric criterion |
|---|---|---|
| 1 | What are the paper's main contributions and findings, in your own words? | Understanding of key concepts |
| 2 | How does the method compare with existing methods? Advantages and limitations? | Critical analysis |
| 3 | Where could it be used? Give at least one real example. | Application to real-world context |
| 4 | What ethical concerns arise, how do the authors address them, and what else should be considered? | Personal reflection and insights |
| 5 | How did the paper change your understanding? | Clarity and organisation of response |

Each criterion scores 0 to 4: not attempted, beginning, developing, proficient, exemplary. The total is out of 20, and the bands are 20 exemplary, 16–19 proficient, 12–15 developing, 8–11 beginning, 0–7 not attempted.

The difference between 3 and 4 points is the same in every row. A proficient answer restates the paper well. An exemplary answer goes **beyond** it: insights the paper does not state, a comparison with other methods, concrete examples, and critical thinking about ethics.

## Writing each answer at the top level

**1. Contributions.** Name the idea precisely: perturb raw GPS points inside a circle or on its border, *before* feature extraction, so that the recomputed features stay physically consistent. Then add the insight the rubric wants: *why* that order matters (noise added to features can create speed and acceleration values that contradict each other).

**2. Critical analysis.** Every claim needs the paper's evidence, and the evidence must be read correctly. A typical weak answer says the method improved on existing methods by up to 20%. Both halves are wrong. Table 2 compares training **with and without** augmentation, not against other augmentation methods. The 20% is one best cell of 54, in **percentage points**, and 25 of the 54 results are below their baseline. A strong answer says this, then adds what a fair comparison would need: other augmentation methods (for example time-series jittering or warping), standard deviations, and the small test sets (about 12 trajectories for Birds). "Only three datasets" is a fair limitation; the test-set sizes make it sharper.

**3. Application.** "City planning" alone is generic. Make it concrete: a transport agency with few labelled bus and jeepney GPS traces wants to classify vehicle type from phone data, or a wildlife team with 30 tracked birds wants a species classifier. Say which parameters you would set, such as the radius in metres for that setting, and what could go wrong.

**4. Ethics.** First report accurately what the paper does: it names privacy and ownership as the reasons public trajectory data is scarce. Do not credit the authors with safeguards the paper does not describe. Then add the key consideration: **augmentation is not anonymisation.** A copy in which 20–60% of the points moved within a small circle still traces the same home, workplace and daily routine. Publishing "synthetic" trajectories made this way could still expose the original person. Further points: consent of the people tracked, and the danger of training on synthetic data that looks more varied than the real population.

**5. Reflection.** Reflect on something that changes how you work, not on vocabulary. For example: "I now check where in a pipeline noise is added, because the same augmentation can be consistent on raw data and inconsistent on features", or "I now recompute a paper's headline number from its tables before I quote it."

## The presentation rubric: 100 points

| Part | Criteria (10 points each) | Points |
|---|---|---|
| Content and research quality | problem statement and objectives; review of related literature; methodology; results and analysis | 40 |
| Presentation and defence skills | clarity and organisation; confidence and delivery; visual aids, including the UI if there is one | 30 |
| Question and answer | knowledge of the topic; critical thinking and defence | 20 |
| Overall impact | relevance and significance | 10 |

Each criterion is graded excellent (10), good (8), satisfactory (6), needs improvement (4) or poor (2).

Two consequences for planning:

- **Content is 40%; delivery is 30%.** Give each of the four content criteria a clearly labelled slide or section. A missing literature review costs as much as poor delivery.
- **The Q&A is 20%, and it is predictable.** Panels ask about the weak points. For this course's projects, prepare answers to: Why this k, and how did you score the clusters (week 24, lesson 04; week 25, lesson 02)? Is the outcome among your features (lesson 05)? How was the data collected, and was that allowed (lesson 03)? What would you do with twice the time? A calm "we found this weakness and here is how we would fix it" scores under critical thinking. Defending a mistake you could have found does not.
