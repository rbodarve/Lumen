---
id: w32-01-one-file-many-readers
title: "One file, many readers: the contract around combined_data.csv and the pickles"
week: 32
order: 1
minutes: 45
objectives:
  - list the column layouts that different scripts write to, and expect from, one CSV file
  - explain why several scripts saving scaler.pkl under one name makes results depend on run order
  - save preprocessing and model as one pipeline object with its feature names
  - write a check that fails loudly when a file does not match the layout a script expects
sources:
  - {id: nu-ccadmacl, scope: "Scratch Code/anal2.py (create_dataset saving combined_data.csv), super.py (perform_pca_analysis, analyze_clusters, save_combined_data), model-training.py, poster-genre-predictor.py, poster-genre-predictor_v2.py, tv-poster-analyzer.py (model loading and reference data)"}
verified: false
---
# One file, many readers: the contract around combined_data.csv and the pickles

The scratch-code folder holds about a dozen Python scripts written while the poster project grew. Weeks 26 and 27 read the notebooks one at a time. This lesson reads the scripts together, because their main problem only shows up that way: they pass data to each other through files with fixed names, and they disagree about what is inside.

## Who writes combined_data.csv

Two scripts write a file named `combined_data.csv`, with different columns:

| Writer | Columns |
|---|---|
| `anal2.py` | imdb_id, r_mean, g_mean, b_mean, w_mean, rating, year |
| `super.py` | the same seven, then PC1, PC2, …, a second imdb_id (it rides along inside the PCA table) and a cluster column; the genre columns go to a separate genres_data.csv |

`super.py`'s `save_combined_data` also reads a global variable `df` that is not one of its parameters, so it works only when called from the script's own main block.

## Who reads it, and what each one assumes

| Reader | Assumes |
|---|---|
| `poster-genre-predictor.py` | drops imdb_id and passes the rest to the saved scaler, so exactly the six raw columns, in order |
| `poster-genre-predictor_v2.py` | the first three columns are "the first 3 PCA components", a `cluster` column exists, and so do `genre_` columns |
| `model-training.py` | it can drop imdb_id, title and genres (with `errors='ignore'`) and has a `genres` column to train on |
| `tv-poster-analyzer.py` | every column except imdb_id and title is a numeric feature for nearest neighbours |

No layout satisfies all four, and neither writer gives `model-training.py` its `genres` column. With `anal2.py`'s file, version 2 fails at the missing `cluster` column. With `super.py`'s file, the first predictor sends PCs, the second id (read back as `imdb_id.1`) and the cluster column into a scaler fitted on six columns and fails. Version 2 gets further with `super.py`'s file but still fails. It first finds no `genre_` columns, so the cluster's genre list comes out empty without complaint. Then its "first 3 PCA components" turn out to be imdb_id, r_mean and g_mean, and the neighbour search fails on the id strings.

## Who writes scaler.pkl

The pickles have the same problem. The analysis scripts save `scaler.pkl`, `pca_model.pkl` and `best_cluster_model.pkl` with joblib. `model-training.py` saves `scaler.pkl` and `pca.pkl` (a different PCA, keeping 95% of the variance) with pickle, plus three random forests. Both write `scaler.pkl` into the working directory. Whichever ran last wins, and the GUI that loads it has no way to know which scaler it got, or whether its PCA was fitted on the output of that scaler.

When a prediction looks wrong, the cause could be any of: the run order, a file from an older sample, or a column mismatch that happened to have the right width. None of these leaves a trace.

## The fix: one object, one schema, one check

Three habits remove the whole class of bugs.

**1. Save preprocessing and model together.** A scikit-learn `Pipeline` of `StandardScaler`, `PCA` and the model is one object. Save it once, load it once, and the scaler and PCA can never come from different runs. Fitted on a DataFrame, scikit-learn records the column names in `feature_names_in_`, and recent versions warn or fail when you later pass a frame with other names.

**2. Give files versioned, specific names.** `combined_data.csv` says nothing. `poster_features_v2_seed42_n50000.csv`, or a folder per run with a small JSON file describing the columns, the seed and the code commit, says what the file is. Week 29's results log is the same idea.

**3. Check the layout at the boundary.** The first thing a reader does with a file is compare its columns with what it expects, and stop with a clear message if they differ. A check costs three lines and turns a silent wrong prediction into an error that names the problem.

```python
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import joblib

FEATURES = ["r_mean", "g_mean", "b_mean", "w_mean"]

def require_columns(df, expected):
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    return df[expected]

df = pd.read_csv("poster_features_v2.csv")
X = require_columns(df, FEATURES)
model = make_pipeline(StandardScaler(), PCA(0.8), KMeans(2, n_init=10, random_state=42)).fit(X)
joblib.dump(model, "poster_clusters_v2.joblib")   # one file holds scaler, PCA and k-means
```
