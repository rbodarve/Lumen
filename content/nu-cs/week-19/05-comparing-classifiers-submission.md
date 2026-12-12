---
id: w19-05-comparing-classifiers-submission
title: "Exercise 9: comparing six classifiers fairly and submitting probabilities"
week: 19
order: 5
minutes: 40
objectives:
  - compare several classifiers with one cross-validation scheme, one metric and one preprocessing rule
  - match the comparison metric to the competition's scoring metric
  - explain why ROC AUC needs predicted probabilities, not 0/1 labels
  - produce a submission file in the sample's exact format
sources:
  - {id: nu-ccmaclrl, scope: "Week 11/Exercise9.ipynb (choosing the best performing model: dataset, test and sample submission files; six classifiers with cross-validation; compare; generate submission)"}
verified: false
---
# Exercise 9: comparing six classifiers fairly and submitting probabilities

Exercise 9 asks for k-NN, logistic regression, naive Bayes, SVM, decision tree and random forest on the Kaggle playground loan-approval
data (Season 4, Episode 10), each with cross-validation, then a comparison and a submission from the best model. The data is online only,
so this lesson uses a synthetic dataset with the same shape of problem: 6 000 applicants, 12 features, 14.4% positive (`loan_status` = 1).

## One scheme for every model

A fair comparison fixes everything except the model:

```python
from sklearn.model_selection import StratifiedKFold, cross_validate
cv = StratifiedKFold(5, shuffle=True, random_state=0)           # same folds for all
models = {
    "knn": make_pipeline(StandardScaler(), KNeighborsClassifier()),
    "logreg": make_pipeline(StandardScaler(), LogisticRegression()),
    "nb": GaussianNB(),
    "svm": make_pipeline(StandardScaler(), SVC()),
    "tree": DecisionTreeClassifier(random_state=0),
    "rf": RandomForestClassifier(200, random_state=0),
}
for name, m in models.items():
    r = cross_validate(m, X_train, y_train, cv=cv, scoring=["accuracy", "roc_auc"])
```

The scaler goes inside the pipeline for the distance- and gradient-based models (week 18), so each fold fits it on its own training part.
Trees and naive Bayes do not need it. The full table is in lesson 3: the random forest leads on ROC AUC (0.957 ± 0.005), the SVM on
accuracy (0.952).

## Use the competition's metric

The competition scores submissions by ROC AUC. Compare models by the same metric, or you may pick the wrong one: here accuracy would
choose the SVM and AUC the forest. Decide the metric before looking at the table.

ROC AUC asks: if you take a random approved and a random rejected applicant, how often does the model give the approved one a higher
score? (Week 11.) It needs a **score**, not a yes/no answer.

## Submit probabilities, not labels

The exercise's template ends with

```python
y_pred = model.predict(dt)
submission_df = pd.DataFrame({"id": id, "loan_status": y_pred})
```

`predict` returns 0 or 1. With only two distinct values, the ranking is coarse: every predicted "1" ties with every other. On the
held-out quarter of the synthetic data, the same random forest scores:

| what is submitted | test ROC AUC |
|:--|--:|
| `predict` (0/1 labels) | 0.834 |
| `predict_proba(...)[:, 1]` (probability of approval) | **0.943** |

Same model, same rows: eleven points lost only by submitting labels. For an AUC-scored competition, submit the probability of the
positive class:

```python
proba = best_model.predict_proba(X_test_file)[:, 1]
pd.DataFrame({"id": test["id"], "loan_status": proba}).to_csv("submission.csv", index=False)
```

For an accuracy-scored competition, labels are right. Read the evaluation page first.

## The final steps

1. Choose the model by cross-validated AUC on the training file.
2. Refit the chosen pipeline on **all** of the training file.
3. Prepare the test file with the same pipeline (encoders and scalers fitted on training data; week 18).
4. Predict probabilities, write the file with the sample's header (`id`, `loan_status`) and row count, and take the IDs from the test
   file.

## Common mistakes

- Different folds or different preprocessing for different models.
- Comparing by accuracy when the competition scores AUC.
- Submitting `predict` output to an AUC-scored competition.
- Forgetting to refit the winner on all training rows before predicting the test file.
