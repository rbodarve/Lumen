---
id: w27-01-joint-conditional-and-bayes
title: "Joint, conditional and Bayes: checking a probability activity"
week: 27
order: 1
minutes: 50
objectives:
  - compute a joint probability from a marginal and a conditional, and say which numbers a question must give
  - tell a conditional probability from its reverse, and turn one into the other with Bayes' rule
  - recognise a question that the given facts cannot answer
  - check an answer that is right by coincidence
sources:
  - {id: nu-ccadmacl, scope: "Course Materials/1 - Generative vs Discriminative Models/Probabilities_Activity.pdf (Stories 1 to 10 with tasks and answers)"}
verified: false
---
# Joint, conditional and Bayes: checking a probability activity

Generative and discriminative models (next lesson) differ in which probability they learn: the joint p(x, y) or the conditional p(y | x). The course's probability activity practises exactly these two. It has ten short stories, each with a task and an answer. Seven answers are right and three are not. Two of those three questions cannot even be answered from the facts given. And one of the seven right answers is right only by coincidence. Finding which is the best practice the activity offers.

## The three rules you need

With x the condition (place, group, weather) and y the outcome:

- **Product rule.** p(x, y) = p(x) · p(y | x). A joint probability needs the **marginal** p(x), not only the conditional.
- **Marginal by summing.** p(y) = Σₓ p(x) · p(y | x).
- **Bayes' rule.** p(x | y) = p(x) · p(y | x) / p(y). It turns the conditional you were given into the reverse one.

Before you calculate, ask two questions. Which probability does the task want: joint, conditional, or reverse conditional? And does the story give every number that formula needs?

## Stories that are right

Stories 5, 6 and 8 ask for a joint probability and give both the marginal and the conditional. For example, in story 6, p(sunny) = 0.6 and p(high yield | sunny) = 0.9, so p(sunny, high) = 0.6 × 0.9 = 0.54.

Stories 2, 4 and 9 ask for p(y | x) and give it directly. The other numbers in those stories (group sizes, sales shares) are there to distract you.

## Story 1: the wrong marginal

The task asks for p(mountain, gold). The story gives p(gold | mountain) = 0.3, but the only marginal it gives is p(lake) = 0.6. The answer multiplies 0.3 by 0.6, the **lake's** probability.

The correct formula is p(mountain) × 0.3. We only know that p(mountain) + p(cave) = 0.4. So the answer could be anything from 0 to 0.12, and the question **cannot be answered** as written. A good answer says so and names the missing number.

## Story 3: two conditionals multiplied

The task asks for p(Grade 8, Science). The story gives p(Math | Grade 8) = 0.8 and p(Science | Grade 8) = 0.2. The answer multiplies them: 0.8 × 0.2 = 0.16. That product has no meaning: these are two outcomes of the same condition, and together they add up to 1.

A joint needs p(Grade 8), which the story does not give. What the story does support is the **conditional** p(Science | Grade 8) = 0.2.

## Story 7: the conditional the wrong way round

The task asks for p(teen | clothing). The story gives the reverse: p(clothing | teen) = 0.5. The answer reports 0.5. Bayes' rule gives the real value:

$$p(\text{teen} \mid \text{clothing}) = \frac{0.4 \times 0.5}{0.6 \times 0.3 + 0.4 \times 0.5} = \frac{0.20}{0.38} \approx 0.526.$$

Confusing p(A | B) with p(B | A) is common enough to have a name: the *confusion of the inverse*. In medicine it is the difference between "how often does the test detect the disease" and "how likely is the disease if the test is positive".

## Story 10: right by coincidence

The task asks for p(carnivore | night), a reverse conditional again. The answer is 70%. The story says that 70% of carnivores feed at night, so the answer may simply repeat that number. Bayes' rule gives:

$$p(\text{carnivore} \mid \text{night}) = \frac{0.4 \times 0.7}{0.6 \times 0.2 + 0.4 \times 0.7} = \frac{0.28}{0.40} = 0.70.$$

The two numbers happen to be equal. Change one input, for example make carnivores 30% of the animals, and they separate: p(carnivore | night) becomes 0.21 / 0.35 = 0.60. When you check work, check the method, not only the final number.

## Computing it in code

When the facts come as a table of counts, pandas gives every probability at once:

```python
import pandas as pd

df = pd.DataFrame({"x": [1, 1, 2, 2], "y": [0, 0, 0, 1]})
joint = pd.crosstab(df.x, df.y, normalize="all")       # p(x, y)
cond = pd.crosstab(df.x, df.y, normalize="index")      # p(y | x), rows sum to 1
reverse = pd.crosstab(df.x, df.y, normalize="columns") # p(x | y), columns sum to 1
```

These four rows are the example from the lecture slides. The joint is 0.5, 0, 0.25 and 0.25, and p(y = 1 | x = 2) = 0.5.
