---
id: w14-06-svm-image-recognition
title: "Recognising images with SVMs: pixels as features, PCA, a grid search and an honest baseline"
week: 14
order: 6
minutes: 45
objectives:
  - turn images into feature vectors and explain what is lost
  - chain StandardScaler, PCA and an RBF SVM in one pipeline and tune C and gamma with GridSearchCV
  - recognise when the best value sits on the edge of a grid and extend it
  - compare an elaborate pipeline against a plain default model before trusting it
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Facial_recognition_using_SVM.ipynb (load LFW, split, StandardScaler, linear SVC, evaluate)"}
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Support_Vector_Machines_In_Depth.ipynb (example: face recognition with PCA, RBF SVC and GridSearchCV over C and gamma)"}
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Personal_Face_Recogntion_using_SVM.ipynb (load your own images, SVC, test on new images)"}
verified: false
---
# Recognising images with SVMs: pixels as features, PCA, a grid search and an honest baseline

The course has three face-recognition notebooks:

- one uses the *Labeled Faces in the Wild* (LFW) photos;
- the "SVM in depth" notebook adds PCA and a grid search;
- a third classifies your own photos from Google Drive.

LFW must be downloaded (`fetch_lfw_people`), and the personal notebook needs Drive and OpenCV, so none of them run offline
here. The method is the same for any image set. This lesson applies it to the handwritten digits that ship with scikit-learn (week
11), and explains each step of the face notebooks along the way.

## Images as vectors

An SVM needs a fixed-length vector per sample. The notebooks flatten each image: LFW at `resize=0.4` gives 50 × 37 = 1 850 pixels
per face; a digit gives 8 × 8 = 64. The notebook's comment says it plainly: relative pixel positions are ignored by this model. Shift a
face two pixels to the right and, to the SVM, it is a completely different vector. Convolutional networks, later in the curriculum,
are built to respect position.

`fetch_lfw_people(min_faces_per_person=70)` keeps only people with at least 70 photos. That gives seven people, dominated by one
politician with over 500 images. With such imbalance, per-person recall matters more than overall accuracy.

## Step 1: scale

The LFW notebook standardises the pixels, fitting the scaler on the training split and only transforming the test split. That is
correct. Inside a pipeline, it happens automatically and also inside cross-validation.

## Step 2: PCA to compress

1 850 correlated pixel values are many features for fewer than 1 000 training faces. **Principal component analysis (PCA)** finds the
directions of greatest variance and keeps the top few. The in-depth notebook uses larger images
(62 × 47 = 2 914 pixels) and keeps 150 components of the faces ("eigenfaces"). For
the digits, 28 components already keep 95% of the pixel variance:

```python
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

digits = load_digits()
X_tr, X_te, y_tr, y_te = train_test_split(digits.data, digits.target, test_size=0.25, random_state=42)
PCA(n_components=0.95).fit(X_tr).n_components_    # 28 (from 64)
```

`whiten=True` rescales each component to unit variance, which suits the RBF kernel's distances. PCA appears here as a preprocessing
step. The course covers it properly later.

## Step 3: tune C and gamma with a grid search

```python
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

X_tr, X_te, y_tr, y_te = train_test_split(digits.data, digits.target, test_size=0.25, random_state=42)
pipe = make_pipeline(StandardScaler(), PCA(n_components=30, whiten=True, random_state=42), SVC(kernel="rbf", class_weight="balanced"))
grid = GridSearchCV(pipe, {"svc__C": [1, 5, 10, 50], "svc__gamma": [0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05]}, cv=5)
grid.fit(X_tr, y_tr)
grid.best_params_          # {'svc__C': 50, 'svc__gamma': 0.01}
grid.best_score_           # 0.974 (cross-validated)
grid.score(X_te, y_te)     # 0.980
```

The search fits 4 × 6 × 5 = 120 models; here it took about 10 seconds.

**Look at where the winner sits.** C = 50 is the **largest** value in the grid. The true optimum may lie beyond it, so extend
the grid (e.g. 50, 100, 500, 1000) and search again. Here the wider search returns the same winner, C = 50 and γ = 0.01, so the edge
was harmless. You only know that because you checked. The in-depth notebook gives the same advice; its own winner (C = 5, γ = 0.001)
fell inside the grid.

## Step 4: compare with the plain model

Before celebrating 98.0%, try the simplest thing:

| Model on the same split | Test accuracy |
|---|---|
| `SVC()` on raw pixels (all defaults) | **98.7%** |
| `SVC(kernel="linear")` on raw pixels | 98.2% |
| Scaler + PCA(30, whitened) + tuned RBF SVC | 98.0% |

The gap is only 3 images of 450, so check it with cross-validation on the training set: 98.3% for the default RBF SVM, 97.4% for the
tuned pipeline. The default model wins there too. The digits' pixels already share one scale (0-16), and here standardising hurts: a
scaler plus a default `SVC()` drops to about 97%, probably because it blows up edge pixels that are almost always 0. PCA has more to offer on faces, with
thousands of pixels and few samples. On 64 digit pixels, it does not earn its place.

The general lesson is the one from week 12's Titanic baselines: **always score a plain default model first.** Complexity has to
earn its place in cross-validation.

## Your own photos

The personal notebook's workflow is the realistic one:

1. Collect labelled images.
2. Resize them all to one shape and convert to grey.
3. Flatten them, split, and fit `SVC(gamma="scale")`.
4. Test on photos the model has never seen.

Three cautions:

- **Tiny test sets.** The notebook has 10 photos, so its test set is 2 photos. It reports 100% accuracy. Then it tries two new photos, and
  the prediction for one of them appears to be wrong (the file name points to the other person). Two test photos prove nothing.
- **Leakage through near-duplicates.** Burst photos of the same moment in both train and test inflate accuracy, the same issue as
  week 13's duplicate SMS messages. Split by session or day.
- **Privacy.** Face data is personal data. Collect it only with consent, keep it out of shared repositories, and delete it when the
  exercise is done.
