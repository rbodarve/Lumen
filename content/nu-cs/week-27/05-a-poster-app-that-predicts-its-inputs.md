---
id: w27-05-a-poster-app-that-predicts-its-inputs
title: "A poster app that predicts its own inputs: leakage and placeholders"
week: 27
order: 5
minutes: 55
objectives:
  - recognise target leakage when the target is part of the features, also after PCA
  - explain why a training-set error says nothing about new data, and compare a test error with a baseline
  - predict what a placeholder value does after scaling, and why feeding predictions back in does not fix it
  - list what must be saved with a model so that an app does not retrain at every start
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/upload_new2/tvGUI.py (TVPosterAnalyzer: loads scaler, PCA and cluster model, train_regression_models with random forests on PC1 to PC3, analyze_image with placeholder rating and year, genre guess from the cluster)"}
verified: false
---
# A poster app that predicts its own inputs: leakage and placeholders

The project ends with a small Tkinter app, `tvGUI.py`. You pick a poster image, and it shows a predicted genre, rating and release year. The window works, and the numbers look plausible. They are not predictions in any useful sense. Following them step by step teaches the most common way a model fools its own author.

## What the app does

At start-up it loads the scaler, the PCA model and the k-means model from the notebook (lesson 04), and the table `combined_data.csv`. Then it trains two random forests:

- one predicts **year** from the first three principal components, PC1 to PC3;
- one predicts **rating** from the same three components.

It prints the mean absolute error of each forest, computed on the rows it was just trained on.

When you pick a poster, it computes the four colour means. It needs six inputs for the scaler (colours, rating, year), so it fills rating and year with **0**, transforms, and predicts year and rating. Then it puts those predictions back in place of the zeros, transforms again, and predicts once more. The cluster of the result picks the three most common genres.

## 1. The target is inside the features

The six features of the PCA were r, g, b, w, **rating** and **year**. Week 26 lesson 06 showed what PCA made of them: PC1 is colour, while PC2 and PC3 are almost pure rating and year. So "predict rating from PC1 to PC3" means "predict rating from a mix that contains rating". This is **target leakage**.

A simulation built like the project's data shows how strong the effect is. We draw 3 000 rows with `np.random.default_rng(0)`: four colour columns that share one common signal, plus rating (mean 7, sd 1) and year (mean 2010, sd 12) that have no link to colour. Every forest has 100 trees with `random_state=42`, and the test set is 20% (`train_test_split(..., test_size=0.2, random_state=42)`). The explained variance ratios come out as 0.625, 0.169 and 0.164, close to the paper's. A forest that predicts rating from PC1 to PC3 reaches a **test** MAE of 0.031 rating points. Always guessing the mean gives 0.783. A forest that uses colour only gets 0.831, slightly **worse** than the mean, as it should: in this simulation colour carries no information about rating.

So the app's low error measures how well a forest can undo PCA. It says nothing about posters.

## 2. An error on the training rows

`train_test_split` is imported and never used. The forests are scored on the rows they learned from. A random forest can nearly memorise its training data. In the colour-only simulation, the training MAE is 0.304, while the test MAE is 0.831. The training number is far too good, and it would have looked like success.

Any error you report must come from rows the model never saw, and it must be compared with a **baseline**: the mean for regression, the most common class for classification. "MAE 0.30" means nothing alone. "MAE 0.83, against 0.78 for the mean" tells the truth at once.

## 3. A placeholder of zero

A new poster has no known rating or year, so the app writes 0 for both. The scaler then turns year 0 into (0 − mean) / standard deviation. With a mean near 2010 and a standard deviation near 12 (as in the simulation), that is about **−167 standard deviations**. In the simulation, the poster's PC2 and PC3 become about −117 and −124, while real posters lie within a few units of 0.

A random forest does not extrapolate. For any input far outside the training data, it returns the average of whatever leaf the extreme value falls into. In the simulation, the placeholder poster gets a rating of 7.46: a value set by an edge leaf, not by the poster's colours.

The app then feeds that prediction back in and predicts again. That cannot fix the problem: the second prediction depends on the first, and the first was nonsense. It only makes the output look more considered.

The honest design is simple. If rating and year are unknown for new posters, they must not be model inputs. Fit the scaler and PCA on the **colour features only**, and predict rating and year from those. Then report the test error and the baseline. With colour means, expect the model to barely beat the mean.

## 4. The genre "prediction"

The genre line shows the three most common genres in the poster's cluster, each with its share in the cluster. With two clusters, there are only two possible answers. And because the clusters barely relate to genre (NMI 0.019 in the paper's Table III), both answers are nearly the overall genre shares. A label like "Predicted genres" promises more than the method gives. "Most common genres among posters with similar colours" is accurate.

## 5. Training at every start

The two forests (100 trees each) are trained again every time the window opens. Training belongs in the notebook. Save the final models with the other artefacts, in one file with the column list and the library version (lesson 04), and only load them in the app. The app should also check that the file's columns match what it is about to send.

```python
bundle = joblib.load("model.joblib")
assert bundle["columns"] == ["r_mean", "g_mean", "b_mean", "w_mean"], bundle["columns"]
rating = bundle["rating_model"].predict(features[None, :])[0]
```
