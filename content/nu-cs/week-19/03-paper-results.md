---
id: w19-03-paper-results
title: "Writing a machine-learning paper, part 3: results, comparisons and honest conclusions"
week: 19
order: 3
minutes: 40
objectives:
  - build a results table with a baseline, mean ± spread and the metric that matches the question
  - compare two models fold by fold and use a paired test with its caveat
  - explain why the best of many configurations is an optimistic number and how to report it
  - write discussion and conclusion paragraphs that answer the research questions and state limits
sources:
  - {id: nu-ccmaclrl, scope: "Week 12/Machine_Learning_Paper_Guide.pdf (results and discussion: key findings, evaluation, baselines, statistical significance, meaning, patterns, expectations; conclusion)"}
verified: false
---
# Writing a machine-learning paper, part 3: results, comparisons and honest conclusions

The guide lists ten questions for this section, from "what were the key findings?" to "what insights can be drawn from model errors
or failures?". They reduce to three jobs: show the numbers fairly, compare them fairly, and say what they mean without overstating.

## A results table that can be trusted

An example: the loan-approval training file of lesson 5 (58 645 applicants, 14.2% with `loan_status` = 1, 11 features) and seven
classifiers, scored by 5-fold stratified cross-validation on a 75% training part (43 983 rows), with default settings:

| model | accuracy | ROC AUC (mean ± SD) |
|:--|--:|:--|
| majority class (baseline) | 0.858 | 0.500 ± 0.000 |
| decision tree | 0.914 | 0.832 ± 0.003 |
| Gaussian naive Bayes | 0.883 | 0.837 ± 0.007 |
| k-NN (scaled) | 0.932 | 0.878 ± 0.004 |
| SVM, RBF (scaled) | 0.943 | 0.893 ± 0.003 |
| logistic regression (scaled) | 0.912 | 0.901 ± 0.002 |
| **random forest** | **0.950** | **0.933 ± 0.002** |

What makes it trustworthy:

- **A baseline row.** Always predicting class 0 already scores 85.8% accuracy. Without that row, 90% looks impressive.
- **The right metric.** With 14% positives, accuracy hides most of the differences. ROC AUC measures ranking quality and is what
  the loan competition in lesson 5 uses. The forest wins on both metrics here, but the places below it swap. By accuracy the SVM
  is second and logistic regression fifth, below the single tree. By AUC logistic regression is second. The metric decides the ranking,
  so choose it before you look.
- **A spread.** Mean ± standard deviation over the folds shows how much the score moves with the data (week 17).
- **The same folds for every model**, so differences come from the models, not from the splits.

## Is the difference real?

The guide asks whether the results were statistically significant. Compare two models **fold by fold**, on the same folds:

| fold | 1 | 2 | 3 | 4 | 5 |
|:--|--:|--:|--:|--:|--:|
| logistic regression | 0.900 | 0.901 | 0.901 | 0.904 | 0.899 |
| SVM | 0.893 | 0.896 | 0.893 | 0.894 | 0.887 |

Logistic regression wins all five folds, by 0.008 on average. A paired t-test (`scipy.stats.ttest_rel`) gives p = 0.002. Report the test with its caveat: the folds
share training rows, so they are not independent, and the ordinary t-test tends to be too optimistic. Five wins out of five on the same
folds is the more honest evidence. With small differences and a single split, the right statement is often "not distinguishable".

## The best of many is optimistic

If you try 12 configurations and report the best test score, that score is the maximum of 12 noisy numbers. Week 17 showed the same
effect for `GridSearchCV.best_score_`. Three ways to stay honest:

1. Choose by cross-validation on the training data, then evaluate **only the chosen** configuration on the test set.
2. Report all configurations in a table, not only the winner, and mark how the winner was chosen.
3. If different test sets favour different winners, say so in the abstract too. Lesson 4 shows a paper where they did.

## Discussion: what the numbers mean

Go beyond restating the table. For each finding, give the pattern, a likely reason and how sure you are:

> The forest's advantage over the single tree (AUC 0.933 vs 0.832) is consistent with variance reduction by averaging (Section II).
> Its advantage over logistic regression is smaller (0.032) but held in all five folds.

Address the guide's last questions directly: were the results as expected? If not, why might that be? A result that contradicts your
hypothesis, explained carefully, is worth more than a confirmation you cannot explain.

## Conclusion

Answer each research question in one or two sentences, state the contribution, then the **limits** (data source, size, time period,
what was not tested) and concrete future work. Do not introduce new results in the conclusion.

## Common mistakes

- No baseline row.
- Accuracy alone on imbalanced data.
- Picking the metric or the winner after seeing the test scores.
- "Model A outperforms model B" from one split and a 0.5-point gap.
- A conclusion that repeats the abstract and hides the limits.
