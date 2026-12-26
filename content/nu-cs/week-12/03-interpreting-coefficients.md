---
id: w12-03-interpreting-coefficients
title: "Reading a logistic model: odds ratios, p-values and pseudo-R² on the Titanic"
week: 12
order: 3
minutes: 40
objectives:
  - fit a logistic regression with statsmodels and read its coefficient table
  - turn coefficients into odds ratios and explain them in plain words
  - interpret dummy variables relative to their reference category
  - know what McFadden's pseudo-R² measures and what it does not
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/titanic/Titanic (Logistic Regression).ipynb (load and prepare, one-hot encode sex and pclass, predict for a 30-year-old woman in first class)"}
  - {id: nu-ccmaclrl, scope: "Week 8/train.csv (Kaggle Titanic training data, 891 passengers)"}
verified: false
---
# Reading a logistic model: odds ratios, p-values and pseudo-R² on the Titanic

The Titanic passenger list is the classic first logistic-regression project, and the course has three notebooks on it. The data:
891 passengers from the Kaggle training file `train.csv`, with survival (1 = survived), class, sex, age and
more. Only 38.4% survived. This lesson fits the small model from the course's "Titanic (Logistic Regression)" notebook and reads it
like a statistician.

One practical note: the notebooks load the data with `seaborn.load_dataset("titanic")`, which downloads it. Lumen's library does not
include the file. To run the code offline, download `train.csv` from Kaggle's Titanic competition once, then read that CSV. Its column names are capitalised (`Survived`, `Pclass`, `Sex`, `Age`).

## The model

The notebook keeps survival, age, sex and class, one-hot encodes sex and class, and drops rows with a missing age. That leaves 714
of 891 passengers. Here we fit the same model in statsmodels, with `drop_first=True` so that one category of each variable becomes
the **reference**:

```python
import pandas as pd, statsmodels.api as sm
d = df[["Survived", "Age", "Sex", "Pclass"]].dropna()
X = pd.get_dummies(d[["Age", "Sex", "Pclass"]], columns=["Sex", "Pclass"], drop_first=True).astype(float)
model = sm.Logit(d["Survived"], sm.add_constant(X)).fit()
```

| Term | Coefficient (log-odds) | Odds ratio e^w | p-value |
|---|---|---|---|
| const | 3.777 | 43.7 | < 0.001 |
| Age | −0.037 | 0.964 | < 0.001 |
| Sex_male | −2.523 | 0.080 | < 0.001 |
| Pclass_2 | −1.310 | 0.270 | < 0.001 |
| Pclass_3 | −2.581 | 0.076 | < 0.001 |

The reference passenger is a **female in first class**, because those categories were dropped. The constant's odds, 43.7, belong to such
a passenger at age 0, so do not read them as a typical first-class woman's odds.

## Reading the odds ratios

- **Sex_male, 0.080:** at the same age and class, a man's odds of survival are 0.08 times a woman's: about 12 times lower. This is
  "women and children first" in numbers.
- **Pclass_3, 0.076:** at the same age and sex, third-class odds are 0.076 times first-class odds. Second class is 0.27 times.
- **Age, 0.964:** each extra year multiplies the odds by 0.964, about 3.6% lower odds per year. Over 10 years: 0.964¹⁰ ≈ 0.69.

Odds ratios multiply. A third-class man versus a first-class woman of the same age: 0.080 × 0.076 ≈ 0.006 times the odds.

**Odds ratios are not probability ratios.** A 0.08 odds ratio does not mean "8% of the survival probability". The change in
probability depends on where you start on the S-curve. That is why the notebook ends by asking for concrete probabilities.

## Concrete predictions

The notebook asks about a 30-year-old woman in first class. With its scikit-learn model (default L2 penalty, trained on 80% of
the rows), she gets P(survive) = **0.92**. A 60-year-old man in third class gets **0.03**.

Probabilities like these are the honest way to communicate a logistic model to non-specialists.

## p-values

Each p-value tests "this coefficient is zero, given the others". All five are below 0.001 here: each variable adds information on
top of the others. As in week 9, "significant" is not "large", and a p-value does not measure predictive accuracy.

## Pseudo-R²

Logistic regression has no R² in the least-squares sense; there is no sum of squares to explain. statsmodels reports **McFadden's
pseudo-R²**:

```
pseudo-R² = 1 − ln L(model) / ln L(intercept only)
```

It compares the model's log-likelihood (lesson 2) with that of a model that predicts the overall survival rate for everyone. For
this model it is **0.329**. Values from 0.2 to 0.4 are usually considered a good fit for this measure. Do not compare it with a linear
regression's R²: the scales differ.

## Caution: dropping rows

Dropping the 177 passengers with no recorded age is the notebook's shortcut. Those passengers are not a random sample: age is missing
far more often in some groups, for example among third-class passengers. Lesson 4 looks at missing values properly, and lesson 5
keeps all 891 rows with imputation.
