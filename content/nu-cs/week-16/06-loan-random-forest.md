---
id: w16-06-loan-random-forest
title: "Loan approval with a random forest: auditing the preprocessing"
week: 16
order: 6
minutes: 45
objectives:
  - load and explore the course's loan-status data and its missing values
  - find the bug in the notebook's one-line imputation and fix it
  - explain why scaling does not change a tree ensemble's predictions
  - compare the random forest with a one-feature baseline and read its feature importances critically
sources:
  - {id: nu-ccmaclrl, scope: "9 - Ensemble Learning and Random Forest/implementation/Loan_Approval_Prediction_using_Random_Forest.ipynb (load, explore, pre-process, encoding, null value imputation, split, feature scaling, train and evaluate, feature importance)"}
verified: false
---
# Loan approval with a random forest: auditing the preprocessing

The course's last notebook in this unit predicts whether a loan application is approved, using `loanstatus.csv` and a
`RandomForestClassifier`. Lesson 5 explains how a random forest works. This lesson treats the notebook as code to review: it runs
without errors, its score looks reasonable, and one line silently corrupts the data. (The notebook downloads the CSV from the course's
GitHub page. Lumen does not include it.)

## The data

The file has 614 applications and 13 columns: an ID, eleven features and the label `Loan_Status` (Y = approved, N = refused).
422 are approved and 192 refused, so a model that always says "approved" is right 69% of the time.

| feature | type | missing |
|:--|:--|--:|
| Gender, Married, Education, Self_Employed | yes/no or two categories | 13, 3, 0, 32 |
| Dependents | 0, 1, 2 or "3+" | 15 |
| ApplicantIncome, CoapplicantIncome | numbers | 0, 0 |
| LoanAmount | number | 22 |
| Loan_Amount_Term | number (mostly 360) | 14 |
| Credit_History | 1 or 0 | 50 |
| Property_Area | Urban, Semiurban, Rural | 0 |

## The encoding step

The notebook maps each text column to numbers with `.map({...})`, replaces "3+" in Dependents with 3 (an in-place
`replace` on a column, which pandas 2.3 flags with a FutureWarning), and encodes Property_Area as
Semiurban 1, Urban 2, Rural 3. For a tree that ordinal code is harmless: a tree can isolate any single value with two thresholds.
For the linear models of weeks 11–12 it would impose a false order.

One leftover: Dependents still holds the strings "0", "1", "2" next to the integer 3, so the column has dtype `object`. It works only
because scikit-learn converts the object array to floating point when it validates its input. Converting the column with `pd.to_numeric`
is safer.

## The imputation bug

The notebook fills the missing values of seven columns in one call:

```python
df[cols] = df[cols].replace({np.nan: df['Gender'].mode(),
                             np.nan: df['Married'].mode(),
                             ...
                             np.nan: df['LoanAmount'].mean(),
                             np.nan: df['Loan_Amount_Term'].mean()})
```

The intent is clear: modes for the categorical columns, means for the numeric ones. But a Python dict cannot hold the same key twice.
Every key here is `np.nan`, so each entry overwrites the previous one, and the dict that reaches `replace` is just

```python
{nan: 342.0}          # the mean of Loan_Amount_Term
```

Every missing value in all seven columns becomes **342.0**. After the call:

| column | values |
|:--|:--|
| Credit_History | 1.0: 475, 0.0: 89, **342.0: 50** |
| Gender | 1.0: 489, 0.0: 112, **342.0: 13** |

`df.isnull().sum()` reports zero missing values, so the notebook's own check passes. Nothing warns. The forest still trains, because a tree can
place thresholds around any value. But the column the notebook's own importance
plot ranks first now contains a value that means nothing.

There is a second mistake in the same call. `.mode()` returns a Series, not a number, because several values can tie. Even alone,
`{np.nan: df['Gender'].mode()}` leaves the gaps unfilled in pandas 2.3. You need `.mode()[0]`.

The fix is one `fillna` per column:

```python
for c in ["Gender", "Married", "Dependents", "Self_Employed", "Credit_History", "Loan_Amount_Term"]:
    df[c] = df[c].fillna(df[c].mode()[0])
df["LoanAmount"] = df["LoanAmount"].fillna(df["LoanAmount"].median())
```

Credit_History then holds only 1.0 (525) and 0.0 (89). As in week 12, compute the fill values on the training rows only, or put the
imputer inside a pipeline. And always check the **values** after imputation, not only the null count.

## Scaling a forest changes nothing

The notebook standardises the features before training. Trees compare one feature with a threshold. Standardising is a monotone
transformation per feature, so every split can be expressed equally well on the scaled or the raw values. With the same random seed,
a forest trained on raw features made **identical** predictions on all 185 test rows. The scaler is harmless but unnecessary; it
matters for KNN, SVMs and regularised linear models, not for trees.

## How good is the model?

With the notebook's split (`test_size=0.3, random_state=0`, 185 test rows) and its data as given:

- The notebook creates `RandomForestClassifier(criterion='gini')` without a seed. Over ten seeds, test accuracy ranged from 0.768
  to 0.795 (mean 0.780). A reported score from one run is one draw from that range. The notebook's saved run shows 0.77.
- Training accuracy is 1.000: fully grown trees memorise. The notebook's comment says "Evaluating on Training set", but the code
  evaluates on the test set, which is the right choice.
- With seed 0: accuracy 0.795. Approved loans: precision 0.82, recall 0.92. Refused loans: precision 0.69, recall **0.47**. The model
  misses more than half of the refusals.

Now a baseline that needs no model at all: **approve if Credit_History = 1, otherwise refuse.** On the same test rows it scores
**0.789** (the 342s count as "not 1"). Seed 0 gives the forest's best score of the ten, and it beats the rule by one loan. The average forest
(0.780) loses to the rule.

Now repair the imputation and run both again:

| data | forest, mean of 10 seeds (range) | one-rule baseline |
|:--|--:|--:|
| 342.0 in every gap | 0.780 (0.768–0.795) | 0.789 |
| mode and median fill | 0.790 (0.773–0.805) | **0.827** |

The fix helps the rule most. It now approves the applicants with no credit record, and in this file 74% of those were approved. With
clean data, one line of logic beats every one of the ten forests. A forest that loses to one rule has not earned its place.

## Feature importances

`model.feature_importances_` (seed 0) ranks Credit_History first (0.28), then ApplicantIncome (0.19), LoanAmount (0.18) and
CoapplicantIncome (0.11). Two cautions:

- These are **impurity-based** importances: the total Gini decrease each feature produced across all trees. They favour continuous
  features with many possible thresholds, such as incomes, even when those features predict little on new data.
- They describe the model, not the world. They say Credit_History drives this forest's decisions, which the one-rule baseline
  confirms. They do not say why loans are approved.

`sklearn.inspection.permutation_importance` on held-out data is the more reliable check. It shuffles one feature at a time and measures
the drop in score. On the test rows, shuffling Credit_History costs 0.149 of accuracy. Every other feature costs less than 0.01, and
shuffling ApplicantIncome or LoanAmount costs nothing. The incomes ranked high above because they offer many thresholds, not because
they predict.

## Common mistakes

- Building a dict with repeated keys. Python keeps only the last value, silently.
- Trusting `isnull().sum() == 0` as proof that imputation worked.
- Scaling features for a tree model and believing it helped.
- Reporting an unseeded forest's single score without its spread, or without a simple baseline next to it.
