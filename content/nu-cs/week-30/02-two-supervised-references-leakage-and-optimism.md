---
id: w30-02-two-supervised-references-leakage-and-optimism
title: "Two supervised references: features from the future and labels from a formula"
week: 30
order: 2
minutes: 45
objectives:
  - list the features of a rating model that would not exist for an upcoming show
  - explain why the error of a model picked by backward search is an optimistic estimate
  - check a paper's accuracy claims against each other and against a confidence interval
  - recognise a target that is a formula of the inputs, and what accuracy then measures
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/256_poster.pdf (motivation, data table of features, linear model diagnostics, improved model with backward search and cross-validation, comparison between models, classification into rating categories, k-means with K = 3, PCA)"}
  - {id: nu-ccadmacl, scope: "Paper/References/Multi-Class Prediction of Obesity Risk using Decision Tree Classifier and Random Forest Classifier (abstract, data description and preparation, 80/20 split, model evaluation and comparison, results)"}
verified: false
---
# Two supervised references: features from the future and labels from a formula

The paper's reference folder holds two supervised studies beside the poster papers. One is a course-project poster from a university machine learning class: it predicts the IMDb rating of TV series. The other is a student paper that predicts obesity risk levels with a decision tree and a random forest. Both report tidy numbers. Each has one central problem that the numbers hide, and both problems are common in student projects, including this course's.

## The rating poster: what an upcoming show does not have

The poster's motivation is to find features of well-received series and recommend; its classification section says the model can predict the most likely rating category of an upcoming show. Its features include genre, release year, number of seasons, episodes per season, run time, aspect ratio and colour, and also the number of ratings, the number of critic reviews and the number of user reviewers.

Sort these by when they become known:

| Known before the first episode | Known only after the show has aired for a while |
|---|---|
| genre, release year, run time, aspect ratio, colour | number of ratings, critics, reviewers |
| planned episodes per season | number of seasons |

The right-hand column is the future. Popular shows collect more ratings and get renewed for more seasons because they are popular. A model that uses those columns partly predicts the rating from consequences of the rating. It can be a fine descriptive model ("what do well-rated shows look like?"), but its error says nothing about upcoming shows. For that purpose, train only on the left-hand column, as week 27 did when it removed rating and year from the poster app's inputs.

## The rating poster: the selected model's error

The poster compares three linear models by estimated generalization error: all features (0.3456), locally weighted regression (0.3398), and a model whose features and interactions were chosen by backward search, with cross-validation at each step (0.3321). The selected model wins.

Week 28 met this pattern with RFECV. When cross-validation both chooses the features and reports the error, the winner's score is optimistic: among many candidate feature sets, the one chosen is partly the one that got lucky on these folds. The gap between 0.3456 and 0.3321 is small, about 4%, which is the size of gap such selection can produce by itself. An honest comparison wraps the whole backward search inside an outer cross-validation loop (nested cross-validation) or tests once on held-out data.

Two smaller points. The rating categories are "Fair" below 8, "Good" from 8 to 9 and "Very popular" from 9 to 10; with cut-offs this high, check the class counts before trusting accuracy. And the poster's k-means uses K = 3 because the authors wanted three groups, which is a choice, not a finding.

## The obesity paper: numbers that disagree

The obesity paper's abstract gives accuracies of 85% (decision tree) and 90% (random forest). Its results section gives 0.84 and 0.89 for the same models, and says the forest gains "6 percentage points" over the baseline. 0.89 − 0.84 is 5 points; 90 − 85 is also 5. Small slips, but they show that the text and the tables were not produced from one source. Generate numbers in the text from the same results file as the tables.

Is a 5-point difference even reliable? An accuracy is a proportion, so its standard error is roughly √(p(1 − p)/n) for a test set of n rows. The paper does not state n. Its confusion-matrix text gives diagonal counts of 802, 640 and 553 for three of the seven classes, so the test set holds at least about 2,000 rows. With n = 2,000 and p = 0.85, the standard error is about 0.008, so a 95% interval is about ±1.6 points for each model. A 5-point gap is well outside that, so here the difference is very likely real. With a small test set, say n = 400, the interval would be ±3.5 points, and the same gap would be borderline. Two models scored on the same test rows are best compared with a paired test (for example McNemar's). Always state n, so that readers do not have to reconstruct it from a figure caption.

## The obesity paper: a label that is a formula

The paper names its target NObeyesdad, the label column of a widely used public dataset on eating habits and physical condition. The dataset's own documentation describes two properties that matter here; check them against the copy you use:

1. The obesity levels were assigned from body mass index, which is weight divided by height squared, with standard cut-offs (18.5, 25, 30 and above).
2. Most of the rows are synthetic: they were generated with SMOTE from a smaller set of survey answers.

The paper says only that "relevant variables" were used. If height and weight are among them, the classifier's job is to rediscover a formula of two of its inputs. A tree does that well with a few splits, so high accuracy measures that, not insight into lifestyle risk. A study about lifestyle factors should drop height and weight, or say clearly that the label is derived from them.

The synthetic rows add a second problem. SMOTE makes new rows by interpolating between real neighbours. After a random 80/20 split, many test rows have near-copies in the training set, and the test accuracy is optimistic, as with the duplicated posters in week 26.

```python
def bmi_class(height_m, weight_kg):
    bmi = weight_kg / height_m ** 2
    if bmi < 18.5:
        return "underweight"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "overweight"
    return "obese"
```
