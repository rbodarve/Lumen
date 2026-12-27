---
id: w32-02-what-the-predictor-scripts-predict
title: "What the predictor scripts predict: invented genres, combined labels and a confidence that is not one"
week: 32
order: 2
minutes: 45
objectives:
  - explain why a hand-written cluster-to-genre table is not a model of the data
  - show what happens when a multi-genre string such as 'Drama, Crime' is used as one class label
  - explain why scoring a model only on its training data says nothing about new posters
  - say why 1 / (1 + mean distance) is not a probability, and what a calibrated score would need
sources:
  - {id: nu-ccadmacl, scope: "Scratch Code/poster-genre-predictor.py (CLUSTER_TO_GENRES, predict_from_poster with placeholders and k nearest neighbours, confidence score, visualize_prediction, Streamlit interface), poster-genre-predictor_v2.py (get_cluster_genres), model-training.py (train_and_save_models), tv-poster-analyzer.py"}
verified: false
---
# What the predictor scripts predict: invented genres, combined labels and a confidence that is not one

Lesson 01 showed that the predictor scripts cannot agree on their input files. This lesson assumes the files are right and reads what the scripts compute. Week 27 already showed that predicting rating and year from components that contain rating and year is circular. Four more problems remain, and each one would survive even a perfect data pipeline.

## Genres from a dictionary

The first predictor maps clusters to genres with a table written into the code:

- cluster 0: Drama, Thriller, Crime
- cluster 1: Comedy, Family, Animation
- cluster 2: Action, Adventure, Sci-Fi

No code derives this table. It resembles the paper's reading of its heatmap (cluster 0 leans to comedy, animation, family and romance; cluster 1 to drama, documentary and crime), but with clusters 0 and 1 swapped. Cluster 2 is invented: in the paper's run k-means with k = 2 won by silhouette, so a cluster 2 never occurs. Cluster numbers are also arbitrary, so any refit can swap them again. And the leanings are weak: purity was 0.337 and NMI 0.019. The output "Predicted genres: Comedy, Family, Animation" is a guess about what clusters might mean, printed as if the model had learned it.

Version 2 fixes the idea: `get_cluster_genres` looks up, for the predicted cluster, the genres that more than 20% of its reference posters carry, and returns the top three. That is data-driven. It still needs the cluster labels in the reference file (lesson 01), and with clusters this weakly related to genre the lists overlap: in the paper both clusters "focus on" comedy and drama, one leaning to each. Reporting the share next to each genre, as version 2 does in its "genre probabilities", is the honest way to show it.

## A label made of several genres

`model-training.py` trains a random forest classifier on `df['genres']`. In the scraped data a show's genres are one string such as "Drama, Crime" or "Comedy, Drama, Romance". Used as a class label, each distinct string becomes its own class. "Drama, Crime" and "Crime, Drama" would even be different classes if the order varied.

With 20 or more genres, the number of distinct combinations runs into the hundreds, many with one or two shows. A classifier cannot learn classes it sees once, and its accuracy on the common combinations says little about genres. Lesson 03 of week 30 gave the right framing: turn the string into one 0/1 column per genre (`MultiLabelBinarizer` in scikit-learn) and train a multi-label model, scored with micro F1 and an empty-guess baseline.

## Trained and never tested

`model-training.py` fits all three forests on every row and saves them. There is no split, no cross-validation and no score. A random forest fitted on its training data can reproduce that data almost perfectly, so any number computed on the same rows later would look excellent and mean nothing. The GUI then shows the forests' outputs for new posters with no estimate of how wrong they might be.

The minimum is a held-out test set, created before any fitting, and a baseline next to each score: the mean rating for regression, the empty guess for genres.

## A "confidence" that is a distance

Both predictor versions report `confidence = 1 / (1 + mean distance to the 5 nearest neighbours)`, and the Streamlit interface shows it as a progress bar. It behaves like a confidence in one way: it falls as the poster gets farther from the reference posters. But:

- **Its scale is arbitrary.** Distances in standardized PCA space depend on how many components are kept and how the data are spread. A value of 0.6 has no meaning outside one fitted model.
- **It is not calibrated.** A calibrated confidence of 0.6 would mean that predictions with that score are right about 60% of the time. Nothing here was compared with outcomes.
- **It measures familiarity, not correctness.** A poster in a dense region of colour space gets high "confidence" even if the genres of its neighbours are mixed. With purity 0.337, they are.

Call it what it is ("similarity to known posters") or calibrate it: hold out labelled posters, bin them by score, and check the hit rate in each bin.

## Smaller points

- `KNeighborsClassifier` is fitted with labels `range(len(reference))` only so that `kneighbors` can be called. `NearestNeighbors` is the class for that, and it can be fitted once at start-up instead of on every prediction.
- The visualisation labels the axes "PC1 (Color Brightness)" and "PC2 (Year/Rating)". Those readings come from one fitted PCA; a refit can reorder or flip components (week 29).
- The summary panel of `visualize_prediction` puts `**bold**` markers inside a matplotlib text box, which prints the asterisks. (The Streamlit page uses the same markers in `st.write`, where they do render as bold.)

```python
from sklearn.preprocessing import MultiLabelBinarizer

genres = ["Drama, Crime", "Comedy, Drama, Romance", "Crime, Drama"]
sets = [[g.strip() for g in s.split(",")] for s in genres]
mlb = MultiLabelBinarizer()
Y = mlb.fit_transform(sets)
print(mlb.classes_)   # ['Comedy' 'Crime' 'Drama' 'Romance']
print(Y)              # rows 1 and 3 are identical: same genres, different string order
```
