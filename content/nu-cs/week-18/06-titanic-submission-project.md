---
id: w18-06-titanic-submission-project
title: "From notebook to submission: the Titanic test file, and planning the course project"
week: 18
order: 6
minutes: 40
objectives:
  - apply the training-time preparation to an unlabelled test file with identical columns
  - write a submission file whose header and row order match the sample
  - explain why the sample submission is a baseline, not the answers
  - "plan a course project that meets the specification: question, data, comparison, figures and references"
sources:
  - {id: nu-ccmaclrl, scope: "Week 8/Exercise6.ipynb (dataset file, test file, sample submission file, generate results)"}
  - {id: nu-ccmaclrl, scope: "Week 8/Exercise6_Solved.ipynb (fill age, one-hot encode, logistic regression, generate results)"}
  - {id: nu-ccmaclrl, scope: "Week 9/CCMACLRL - Project Specifications.pdf (general guidelines, specific requirements, proposal, project submission, rubric)"}
verified: false
---
# From notebook to submission: the Titanic test file, and planning the course project

## Three files

Exercise 6 uses the Kaggle Titanic files that week 12 met. (The download links in the notebook no longer work. Get the three files from
Kaggle's Titanic competition page.)

| file | rows | has Survived? | role |
|:--|--:|:--|:--|
| `train.csv` | 891 | yes | fit and validate |
| `test.csv` | 418 | **no** | predict and submit |
| `gender_submission.csv` | 418 | yes, but guessed | an example of the submission format |

The test file has no labels. You cannot score yourself on it; the competition scores the uploaded predictions. The sample file's
`Survived` column is the rule "every woman survives, every man dies". It is a *baseline* to beat, not the answer key. The solved
notebook's logistic regression agrees with that baseline on 94% of the test passengers, so most of what it learned is "sex". On the notebook's 179 validation
passengers, that one-line rule scores 0.777 and the model 0.799: a gain of 4 passengers.

## The solved workflow, and what to tighten

```
train.csv → fill Age (train mean) → keep Pclass, Sex, Age, SibSp, Parch, Embarked → get_dummies
         → 80/20 stratified split → LogisticRegression → validation accuracy 0.799
test.csv → fill Age (TEST mean) → same columns → get_dummies → predict → submission_file.csv
```

It runs and produces a file. Four details are worth fixing.

1. **Test gaps filled with the test mean.** The training ages average 29.70 and the test ages 30.27. The model learned with 29.70 as
   "unknown age", so the test file should use 29.70 too. Learn every fill value, encoding and scaling on the training data, and apply it
   unchanged to the test file (lesson 1). Here the slip is harmless: both fills give the same 418 predictions. The habit still matters.
2. **Columns that match by luck.** `get_dummies` runs separately on each file. Here both files contain every port and class, so the
   columns happen to agree. Remove the Queenstown passengers from the test file and `predict` stops with
   `ValueError: The feature names should match those that were passed during fit`. `reindex(columns=train_columns, fill_value=False)`
   (lesson 2's exercise) or a fitted `OneHotEncoder` makes it safe.
3. **The header.** The notebook writes the column as `PassengerID`. The sample file says `PassengerId`. Copy the sample's header
   exactly; automatic graders compare names as text.
4. **Where the IDs come from.** The notebook takes the IDs from the sample file and the predictions from the test file. This works
   only because both list the passengers in the same order (they do). Taking `PassengerId` from `test.csv` itself removes the
   assumption.

The solved notebook's logistic regression also prints a `ConvergenceWarning`: age (0–80) sits beside 0/1 dummies and `lbfgs` runs out of
iterations. Scaling age (lesson 3) cuts the work from 169 iterations to 19. Raising `max_iter` above the default 100 also removes the warning. The
validation accuracy does not change.

A dropped detail that does no harm: `df.dropna()` after `get_dummies` removes nothing. The two training passengers without a port get
all-zero port columns, not NaN.

## A safer shape

```python
def prepare(train, test):
    age = train["Age"].mean()
    cols = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Embarked"]
    a = pd.get_dummies(train[cols].fillna({"Age": age}), columns=["Sex", "Pclass", "Embarked"])
    b = pd.get_dummies(test[cols].fillna({"Age": age}), columns=["Sex", "Pclass", "Embarked"])
    return a, b.reindex(columns=a.columns, fill_value=False)

submission = pd.DataFrame({"PassengerId": test["PassengerId"], "Survived": model.predict(X_test).astype(int)})
submission.to_csv("submission.csv", index=False)
```

Before you upload, check three things: 418 rows, the exact header, and 0/1 integers in `Survived`.

## Planning the course project

The project specification asks for a small piece of original machine-learning work, written up as a paper. Its requirements, in short:

- **Task:** implement one or more algorithms and apply them to real data. A comparison of existing algorithms is acceptable. A new
  algorithm must still be compared with at least one other approach.
- **Data:** realistic data from a source such as Kaggle or an open-government portal; not toy datasets.
- **Work:** in a Python notebook (Anaconda, Colab or Jupyter), annotated as you go.
- **Proposal:** the idea, the software you will write, one or two papers you will read, the data source and your partner, by week 7
  (or as your professor instructs).
- **Paper:** ACM format, describing each step, with at least two figures of quantitative results (for example error curves) and at
  least three references to published papers or book sections.
- **Rubric:** five criteria of 20 points each: topic (a clear research question), organisation, quality of content, creativity, and
  completeness (including a full description of the dataset: features, labels and class distribution).

This curriculum's weeks 6–18 give you the parts of a strong project:

| project part | where it was taught |
|:--|:--|
| a baseline to beat | weeks 12 and 16 |
| preprocessing in a pipeline, fitted on training rows | weeks 6, 9 and 18 |
| model selection by cross-validation, test set used once | weeks 16 and 17 |
| learning or validation curves as figures | week 17 |
| an honest report of mistakes and limits | the audits in weeks 9–18 |

Start simple, as the specification itself advises: a baseline and one well-validated model first, then improvements you can measure.

## Common mistakes

- Treating `gender_submission.csv` as the answers.
- Preparing the test file with its own statistics.
- Encoding train and test separately without aligning the columns.
- A header that differs from the sample by one capital letter.
