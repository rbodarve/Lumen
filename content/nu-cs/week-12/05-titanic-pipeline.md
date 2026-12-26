---
id: w12-05-titanic-pipeline
title: "The Titanic model end to end: a preprocessing pipeline, honest scores and the confusion-matrix argument order"
week: 12
order: 5
minutes: 45
objectives:
  - build a ColumnTransformer that imputes, scales and one-hot encodes the Titanic columns
  - compare the model with the right baselines (everyone dies, women survive)
  - call confusion_matrix with arguments in the right order, and display it with today's API
  - use class_weight to trade accuracy for recall on the minority class
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/titanic/Titanic (Logistic Regression).ipynb (build and train, accuracy, cross-validation, confusion matrix, predictions)"}
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/implementation/titanic/titanic.ipynb (train/test split, accuracy_score, confusion_matrix)"}
verified: false
---
# The Titanic model end to end: a preprocessing pipeline, honest scores and the confusion-matrix argument order

Lesson 4 decided how to fill each gap. Now we put the decisions into one scikit-learn object, keep all 891 passengers, and evaluate
the result against sensible baselines. Along the way we fix a swapped-argument mistake in one course notebook.

## The notebook's small model first

The "Titanic (Logistic Regression)" notebook uses age, sex and class, and drops rows with no age (714 left). With its settings
(80/20 split, `stratify=y`, `random_state=0`), it reports:

- test accuracy **83.2%**;
- 5-fold cross-validated accuracy **78.6%**.

The two numbers differ by almost 5 points. One 143-passenger test split is noisy. The cross-validated mean is the more trustworthy
estimate, as week 7 showed with repeated subsampling.

## A pipeline for all the columns

Use seven columns and keep every row:

```python
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression

numeric = ["Age", "SibSp", "Parch", "Fare"]
categorical = ["Pclass", "Sex", "Embarked"]
pre = make_column_transformer(
    (make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeric),
    (make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore")), categorical),
)
model = make_pipeline(pre, LogisticRegression(max_iter=1000))
```

What each piece does:

- `SimpleImputer(strategy="median")` fills Age (and any future Fare gap) with the **training** median.
- `StandardScaler` puts the numbers on one scale for the solver (week 10).
- `most_frequent` fills Embarked with "S"; `OneHotEncoder` turns the three categoricals into 0/1 columns.
- `handle_unknown="ignore"` keeps prediction from crashing if a category never seen in training appears later.

Treating `Pclass` as categorical lets classes 1, 2 and 3 each get their own coefficient. As a number, the model would force the
step from 1 to 2 to equal the step from 2 to 3.

Results with the same 80/20 split: test accuracy **79.3%**, cross-validated accuracy **79.0%**. That is no better than the small
model, which is a realistic outcome. Sex, class and age carry most of the signal; the extra columns add little to a linear model.

## Baselines

A score means little without a comparison. On the 179-passenger test split:

| Model | Test accuracy |
|---|---|
| Everyone dies (majority class) | 61.5% |
| "Women survive, men die" (one rule, no fitting) | 77.7% |
| Pipeline with logistic regression | 79.3% |

The one-line gender rule gets within two points of the model. That tells you where the model's knowledge comes from. It is also a
reminder to always report a simple baseline next to a model.

## The confusion matrix: argument order matters

scikit-learn's signature is `confusion_matrix(y_true, y_pred)`, with rows = actual and columns = predicted. For the small model:

```python
confusion_matrix(y_test, y_pred)      # [[78,  7], [17, 41]]   correct order
confusion_matrix(y_pred, y_test)      # [[78, 17], [ 7, 41]]   transposed
```

The third notebook writes `confusion_matrix(y_pred, y_test)`. The numbers look plausible, but false positives and false negatives
have swapped places. With the correct order: 17 survivors were predicted to die (false negatives) and 7 victims were predicted to
survive (false positives). Read the transposed version naively and you would conclude the opposite. `accuracy_score` is symmetric,
so its argument order does not matter, which is how the habit forms.

To draw the matrix, use `ConfusionMatrixDisplay`. The small-model notebook does this in code, but its text still names the old
`plot_confusion_matrix`, which was removed in scikit-learn 1.2.

```python
from sklearn.metrics import ConfusionMatrixDisplay
ConfusionMatrixDisplay.from_estimator(model, X_test, y_test)
```

## Recall for survivors: class_weight

Survivors are the minority (38%). The pipeline finds only 63.8% of them (recall 0.638, precision 0.786). If missing a survivor is
the costlier error, `class_weight="balanced"` up-weights the minority class in the loss:

| Model | Accuracy | Recall (survived) | Precision (survived) |
|---|---|---|---|
| Default | 79.3% | 0.638 | 0.786 |
| `class_weight="balanced"` | 78.2% | 0.739 | 0.708 |

Accuracy falls by about one point while recall rises by ten. Moving the decision threshold (week 11) has a similar effect. Pick
whichever you can justify, and tune it with cross-validation.

## Predicting for new passengers

```python
new = pd.DataFrame({"Pclass": [1], "Sex": ["female"], "Age": [30], "SibSp": [0], "Parch": [0], "Fare": [80.0], "Embarked": ["C"]})
model.predict_proba(new)[:, 1]
```

Pass raw columns, exactly as in the training CSV. The pipeline repeats every preprocessing step itself. That is the main
practical reason to build one.
