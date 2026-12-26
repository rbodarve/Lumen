---
id: w19-02-paper-methodology
title: "Writing a machine-learning paper, part 2: a methodology someone can replicate"
week: 19
order: 2
minutes: 40
objectives:
  - describe data, preprocessing, setup, algorithms, training, metrics and baselines in the guide's order
  - "record the facts a replication needs: versions, seeds, split sizes, hyperparameters and class balance"
  - justify each choice in one sentence, including one rejected alternative
  - draw the pipeline as a framework figure that matches the text
sources:
  - {id: nu-ccmaclrl, scope: "Week 12/Machine_Learning_Paper_Guide.pdf (methodology: data collection, data pre-processing, experimental setup, algorithm, training procedure, evaluation metrics, baselines and comparative models)"}
verified: false
---
# Writing a machine-learning paper, part 2: a methodology someone can replicate

The guide's summary question for this section is the right test: **how can others replicate your work?** A reader with your data and
your methodology section should be able to reproduce your numbers. Everything else in the section serves that.

## The guide's seven parts

| part | answer these | example sentence |
|:--|:--|:--|
| A. Data collection | source, size, collector, date, features, classes | "1 224 phones from the course's phones_data.csv, released 2013–2021" |
| B. Pre-processing | cleaning, missing values, encoding, scaling | "Rows missing a used feature were dropped (208 of 1 224)" |
| C. Experimental setup | tools and versions, hardware, split, hyperparameters | "scikit-learn 1.7.2; 80/20 split, random_state = 42" |
| D. Algorithm | which models and why | "k-NN, because price should resemble that of similar phones" |
| E. Training procedure | optimisation, cross-validation, tuning | "k chosen from 1–20 by 5-fold CV on the training set" |
| F. Evaluation metrics | which, defined, and why | "RMSE, in price units, because large errors cost most" |
| G. Baselines | what you compare against | "predicting the training mean" |

Open the section with one paragraph and a framework figure that shows the whole pipeline, then the parts in order. The figure and the text
must name the same steps in the same order.

```
data collection → cleaning → split (train | test)
                               │
                   train: encode + scale (fit) → model selection by CV → final fit
                   test:  encode + scale (apply) → one final evaluation
```

Draw the split early in the figure. Where the split sits shows the reader whether any statistic leaked from test to training
(weeks 6 and 18).

## Facts a replication needs

Write these down while you work, not afterwards:

- **Versions.** Library defaults change. `LogisticRegression`'s penalty argument and scikit-learn's plotting helpers both changed in
  recent versions (weeks 11 and 12). Print them in the notebook:

  ```python
  import sys, numpy, pandas, sklearn
  print(sys.version.split()[0], numpy.__version__, pandas.__version__, sklearn.__version__)
  ```

- **Seeds.** Every `random_state` that affects the result: the split, the folds, the model. Week 17 showed that a seed passed to
  `SVC` without `probability=True` does nothing, so name only the seeds that matter.
- **Split sizes and class balance.** "80/20" is not enough: give the row counts and, for classification, the class proportions in each
  part.
- **Hyperparameters.** All non-default values, and the grid you searched, not only the winner.
- **Data version.** Kaggle datasets are updated. Give the download date or a file checksum.

## Justify every choice

The guide asks "why" for each model and metric. One sentence each, with the alternative you rejected, is enough:

> We report MAE as well as RMSE, because RMSE weights a few large misses heavily and MAE shows the typical miss. We did not use R²
> alone, because it hides the error in popularity points.

> We used undersampling of low-popularity songs to test whether the training distribution affects errors on a test set dominated by
> popular songs; we did not use oversampling, because duplicated rows would make cross-validation folds share songs.

"We used a random forest because it is accurate" is not a justification. Accurate compared with what, and on which data?

## Describe, do not teach

The methodology is not a textbook. A sentence on what a random forest is and a citation are enough; the reader can look up the rest.
Spend the words on *your* choices: which features, which split, which settings. A common draft spends a paragraph explaining the
difference between classification and regression and one line on the hyperparameters. Invert that.

## Common mistakes

- No versions, no seeds, or split percentages without row counts.
- Reporting only the winning hyperparameters, not the grid.
- A framework figure that does not match the text.
- Saying a technique "improves accuracy" in the method section. Whether it did is a result, and belongs in section IV.
