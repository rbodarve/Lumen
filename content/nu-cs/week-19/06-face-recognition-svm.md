---
id: w19-06-face-recognition-svm
title: "Exercise 8: your own face recognizer with an SVM, and the two traps in testing it"
week: 19
order: 6
minutes: 40
objectives:
  - "turn a folder of face photos into a feature matrix: grayscale, crop, resize, flatten"
  - build a scaler, PCA and SVM pipeline for the images
  - split by photo session so near-duplicate photos do not inflate the score
  - reject faces of people the model never saw with a probability threshold
sources:
  - {id: nu-ccmaclrl, scope: "Week 10/Exercise8.ipynb (create your own personal face recognition using SVM: display an image, split, train, evaluate, test with new images)"}
verified: false
---
# Exercise 8: your own face recognizer with an SVM, and the two traps in testing it

Exercise 8 asks you to collect photos of a few people, train an SVM to tell them apart, evaluate it, and test it on photos not in the
training set. Week 14 built the method on standard face data (PCA, then an SVM). This lesson covers what changes when the data is your
own photos, and two testing traps that make a home-made recognizer look better than it is.

Ask people before you photograph them for a dataset, and keep the photos private. Faces are personal data.

## From photos to a matrix

```
folder per person ─► read ─► grayscale ─► detect and crop the face ─► resize (e.g. 64 × 64) ─► flatten to 4 096 numbers
                                                                                            ─► one row of X, label = folder name
```

```python
import cv2, numpy as np
from pathlib import Path

detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

def face_row(path, size=64):
    gray = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    if len(faces) == 0:
        return None                      # skip photos with no detected face
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])   # largest face
    return cv2.resize(gray[y:y + h, x:x + w], (size, size)).ravel() / 255.0
```

Cropping matters more than the model. Without it, the SVM learns backgrounds, shirts and lighting: if each person was photographed in a
different room, the "face recognizer" is a room recognizer. Collect photos of each person in several places and lights, and roughly the
same number per person.

The model is week 14's pipeline:

```python
model = make_pipeline(StandardScaler(), PCA(n_components=50, whiten=True, random_state=0),
                      SVC(kernel="rbf", class_weight="balanced", probability=True, random_state=0))
```

`probability=True` works in the course's scikit-learn, but version 1.9 deprecates it and 1.11 removes it (week 14). The replacement is
`CalibratedClassifierCV(SVC(...), ensemble=False)`, which also has `predict_proba`.

PCA cannot have more components than training rows. With 20 photos each of three people, a 5-fold training part has 48 rows, so
`n_components=50` fails; use about 20. Tune `C` and `gamma` by cross-validation
(week 14), not on the test photos.

## Trap 1: near-duplicate photos

A phone in burst mode, or ten selfies in a row, gives photos that are almost identical. A random split puts some of them in training and
their twins in testing, and the test asks the model to recognise a photo it has practically seen.

A stand-in experiment with the digits data shows the effect: each of 600 images becomes six "photos" with small random noise, like six
shots of one pose. Same pipeline, two ways to split:

| split | cross-validated accuracy |
|:--|--:|
| random 5-fold (twins on both sides) | 0.996 |
| `GroupKFold(5)`, groups = original image | 0.973 |

The random split overstates accuracy, here by more than two points, and the gap grows when twins are closer. For faces, give each
photo a **session** label (same day and place) and split by session with `GroupKFold`, or take the test photos on a different day. The
exercise's last step, "test your model using images not in your training set", should mean new sessions, not just new files.

## Trap 2: the stranger

An SVM trained on three people always answers with one of those three, even for a face it has never seen. That is a *closed-set*
classifier, and a recognizer used at a door needs an *open-set* answer: "unknown".

The simplest fix is a threshold on the highest class probability. The stand-in: train on digits 0–4 only (70/30 split), then show it
digits 5–9 as "strangers":

| threshold on max probability | known test images accepted | strangers rejected |
|--:|--:|--:|
| 0.5 | 100% | 39.7% |
| 0.7 | 98.5% | 70.2% |
| 0.9 | 90.4% | 91.2% |

Raising the threshold rejects more strangers, but also turns away more real users. Pick the threshold by which mistake costs more: a
stranger let in, or the owner locked out. Choose it on validation photos, including photos of people outside the training set.

```python
def predict_or_unknown(model, X, threshold):
    p = model.predict_proba(X)
    labels = model.classes_[p.argmax(1)]
    return np.where(p.max(1) >= threshold, labels, "unknown")
```

## Common mistakes

- Training on uncropped photos taken in a different place for each person.
- Random splits over burst or near-identical photos.
- Testing only on known people, so the stranger problem never appears.
- Using `predict` alone, which always names a known person.
