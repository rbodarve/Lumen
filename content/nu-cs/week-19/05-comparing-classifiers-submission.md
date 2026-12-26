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
data (Season 4, Episode 10), each with cross-validation, then a comparison and a submission from the best model. The notebook's links to the
data are dead, but the competition's training file is mirrored on GitHub; Lumen does not include it. The numbers below come from that
file: 58 645 applicants, 11 features (four of them text), 14.2% with `loan_status` = 1.

## One scheme for every model

A fair comparison fixes everything except the model:

```python
from sklearn.model_selection import StratifiedKFold, cross_validate
X_train = train.drop(columns=["id", "loan_status"]); y_train = train["loan_status"]
text = ["person_home_ownership", "loan_intent", "loan_grade", "cb_person_default_on_file"]

def enc(scale):   # one-hot the text columns; scale the numbers only if asked
    return make_column_transformer((OneHotEncoder(handle_unknown="ignore"), text),
                                   remainder=StandardScaler() if scale else "passthrough")

cv = StratifiedKFold(5, shuffle=True, random_state=0)           # same folds for all
models = {
    "knn": make_pipeline(enc(True), KNeighborsClassifier()),
    "logreg": make_pipeline(enc(True), LogisticRegression(max_iter=1000)),
    "nb": make_pipeline(enc(False), GaussianNB()),
    "svm": make_pipeline(enc(True), SVC()),
    "tree": make_pipeline(enc(False), DecisionTreeClassifier(random_state=0)),
    "rf": make_pipeline(enc(False), RandomForestClassifier(200, random_state=0)),
}
for name, m in models.items():
    r = cross_validate(m, X_train, y_train, cv=cv, scoring=["accuracy", "roc_auc"])
```

The encoder and scaler go inside each pipeline (week 18), so each fold fits them on its own training part. Only the distance- and
gradient-based models need the scaler. The full table is in lesson 3. The random forest leads on both ROC AUC (0.933 ± 0.002) and
accuracy (0.950).

## Use the competition's metric

The competition scores submissions by ROC AUC. Compare models by the same metric, or you may pick the wrong one. Here both metrics pick
the forest, but they disagree on second place: accuracy picks the SVM, AUC logistic regression. Decide the metric before looking at the table.

ROC AUC asks: if you take a random approved and a random rejected applicant, how often does the model give the approved one a higher
score? (Week 11.) It needs a **score**, not a yes/no answer.

## Submit probabilities, not labels

The exercise's template ends with

```python
y_pred = model.predict(dt)
submission_df = pd.DataFrame({"id": id, "loan_status": y_pred})
```

`predict` returns 0 or 1. With only two distinct values, the ranking is coarse: every predicted "1" ties with every other. On the
held-out quarter of the file (14 662 rows), the same random forest scores:

| what is submitted | test ROC AUC |
|:--|--:|
| `predict` (0/1 labels) | 0.854 |
| `predict_proba(...)[:, 1]` (probability of approval) | **0.939** |

Same model, same rows: 8.5 points lost only by submitting labels. For an AUC-scored competition, submit the probability of the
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
4. Predict probabilities, write the file with the sample's header (`id`, `loan_status`) and row count (39 098), and take the IDs from
   the test file.

The template's last cell passes the raw test file to `model.predict`, with its `id` and text columns. That works only if `model` is a
pipeline that encodes the text columns and was fitted with `id` as a column, which makes a row number a feature. Drop `id` from both
files before fitting and predicting.

## Common mistakes

- Different folds or different preprocessing for different models.
- Comparing by accuracy when the competition scores AUC.
- Submitting `predict` output to an AUC-scored competition.
- Forgetting to refit the winner on all training rows before predicting the test file.
