---
id: w06-02-features-distance
title: "Feature engineering and distance: why the representation decides the result"
week: 6
order: 2
minutes: 40
objectives:
  - explain memorisation versus generalisation
  - build feature vectors for examples and compare them with a distance table
  - show how one badly scaled feature distorts every distance, and fix it
  - distinguish classification (labelled) from clustering (unlabelled) on the same feature vectors
sources:
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/MIT slides/Introduction to Machine Learning.pdf (6.0002 lecture 11: features and labels, distance between animals, feature engineering matters, labelled vs unlabelled data)"}
verified: false
---
# Feature engineering and distance: why the representation decides the result

A learning algorithm never sees a reptile or a flower. It sees a **vector of numbers** that someone chose to represent it. The MIT
lecture in this week's sources makes the case that this choice, *feature engineering*, often matters more than the algorithm.

## Memorising vs generalising

A lookup table that stores every training example and its label is perfect on the training data and useless for anything new.
**Generalisation** means making good predictions on examples the model has never seen. It requires features in which *similar
things look similar*. Distances between feature vectors measure that similarity directly.

## Animals as feature vectors

Describe each animal with five features: lays eggs, has scales, is poisonous, is cold-blooded (all 0/1), and number of legs.

| animal | eggs | scales | poisonous | cold | legs | label |
|---|---|---|---|---|---|---|
| cobra | 1 | 1 | 1 | 1 | 0 | reptile |
| rattlesnake | 1 | 1 | 1 | 1 | 0 | reptile |
| boa | 0 | 1 | 0 | 1 | 0 | reptile |
| chicken | 1 | 1 | 0 | 0 | 2 | not reptile |
| guppy | 0 | 1 | 0 | 1 | 0 | not reptile |
| dart frog | 1 | 0 | 1 | 0 | 4 | not reptile |
| alligator | 1 | 1 | 0 | 1 | 4 | reptile |

(A guppy gives birth to live young, and a chicken's legs carry scales.)

Using Euclidean distance (lesson w05-06):

```python
import numpy as np
names = ["cobra", "rattlesnake", "boa", "chicken", "guppy", "dart frog", "alligator"]
F = np.array([[1,1,1,1,0], [1,1,1,1,0], [0,1,0,1,0], [1,1,0,0,2],
              [0,1,0,1,0], [1,0,1,0,4], [1,1,0,1,4]], dtype=float)
D = np.sqrt(((F[:, None] - F[None]) ** 2).sum(-1))     # 7×7 table (week 4)
```

The alligator, a reptile, is **4.12** away from every snake, but only **1.73** from the dart frog and **2.24** from the
chicken. Its two nearest neighbours are not reptiles, so KNN with k = 1 or k = 3 calls it "not reptile". Why? `legs` ranges from
0 to 4, while every other feature is 0 or 1. Squared, one difference in legs counts up to 16 times more than a difference in the
important binary features. The *representation* is wrong, not the algorithm.

Two fixes:

1. **Change the feature**: replace `legs` with `has_legs` (0/1). Now every feature has the same range. The snakes move to
   **1.41** from the alligator. The chicken (**1.0**) is still nearest, but with k = 5 the vote is three reptiles against two
   (chicken, guppy), so the alligator becomes "reptile".
2. **Scale the features**: min-max or standardise every column (week 4), so that no column dominates by its units alone.

The chicken staying nearest is a lesson too. Rescaling removed the distortion, but these five features still do not capture what
makes a reptile.

Also note the guppy and the boa: they have **identical** vectors but different labels. No algorithm can separate them with these
features. The only fix is a better feature (for example, `breathes_air`). When two classes overlap in feature space, collect
better features, not a cleverer model.

## Good features

- They carry **signal** about the label (scales and cold blood matter for "reptile"; colour hardly does).
- They are on **comparable scales**, or are scaled before any distance-based method.
- Many features with little signal add **noise**. They make distances less meaningful and overfitting easier. More features are
  not automatically better.

## Labelled or not: classification vs clustering

The same feature vectors support two kinds of learning:

```
 labelled  (features + label)  ─► classification: draw boundaries that separate the known classes
 unlabelled (features only)    ─► clustering: group the points that are close, then interpret the groups
```

The lecture's second example: football players described by height and weight. Without labels, a clustering algorithm finds two
groups, which turn out to be receivers (light) and linemen (heavy). With labels, a classifier learns the boundary between them and
can place a new player. Clustering returns in week 7, and the Data Science subject covers it in depth.

## Summary

- Generalisation requires features in which similar examples are close.
- Distances between feature vectors drive KNN and clustering. One feature with a large range can dominate them all.
- Fix representations by changing features (legs → has_legs) or by scaling them.
- Identical vectors with different labels cannot be separated by any model: add a better feature.
- Labelled vectors → classification; unlabelled vectors → clustering.
