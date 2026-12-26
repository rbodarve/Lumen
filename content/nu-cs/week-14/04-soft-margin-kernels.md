---
id: w14-04-soft-margin-kernels
title: "Soft margins and kernels: the C trade-off, the kernel trick and the RBF gamma"
week: 14
order: 4
minutes: 45
objectives:
  - explain how C trades margin width against training violations
  - show why a linear SVM fails on circular data and how a new feature fixes it
  - describe the kernel trick and the RBF kernel's gamma parameter
  - tune C and gamma together with cross-validation
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/implementation/Support_Vector_Machines_In_Depth.ipynb (beyond linear boundaries: kernel SVM; tuning the SVM: softening margins)"}
verified: false
---
# Soft margins and kernels: the C trade-off, the kernel trick and the RBF gamma

Lesson 3's hard-margin SVM has two limits. It demands perfect separation, so one overlapping point makes it impossible or fragile.
And its boundary is a straight line. The course's notebook fixes the first with **soft margins** and the second with **kernels**.

## Soft margins and C

Real classes overlap. The soft-margin SVM lets points violate the margin, or even cross the boundary, at a price:

```
minimise ½‖w‖² + C · Σ ξᵢ      subject to  yᵢ (w·xᵢ + b) ≥ 1 − ξᵢ,  ξᵢ ≥ 0
```

Each slack ξᵢ measures how far point i falls short of its margin. **C** sets the price of violations:

- **Large C:** violations are expensive, so the margin narrows to fit the training data closely. C = 1e10 in lesson 3 was effectively
  a hard margin.
- **Small C:** violations are cheap, so the margin widens and more points sit inside it.

On 100 blob points that lie closer together but are still separable (`cluster_std=0.8`):

| C | Margin width | Support vectors | Training accuracy |
|---|---|---|---|
| 10 | 0.47 | 4 | 100% |
| 0.1 | 2.04 | 20 | 100% |

The support vectors are the points on or inside the margin. A small C gives more of them, so the boundary averages over more points
and is steadier.
Like ridge's λ in week 8 and logistic regression's C in week 11, C is a regularisation knob. The convention matches logistic
regression: smaller C means stronger regularisation. Tune it with cross-validation.

## When no line works

The notebook's next dataset is two concentric rings (`make_circles(100, factor=.1, noise=.1)`): one class in the middle, the other
around it. No straight line separates them. A linear SVM reaches only 68% training accuracy
(with `random_state=0`; the notebook sets no seed).

Now add one feature, a bump centred at the origin:

```
r = exp(−(x₁² + x₂²))
```

Inner points have r near 1, and outer points have r near 0. In this run, every inner point has r ≥ 0.896 and every outer point
r ≤ 0.495. In 3-D (x₁, x₂, r), a flat plane at r ≈ 0.7 separates the classes perfectly. Projected back to 2-D, that plane is a circle.
The notebook shows this with a 3-D plot.

## The kernel trick

Choosing the right extra feature by hand does not scale. The trick: an SVM's solution and predictions use the data **only through inner
products** xᵢ·xⱼ (lesson 3's w = Σ αᵢyᵢxᵢ). Replace every inner product with a **kernel** function K(xᵢ, xⱼ). The kernel equals an inner
product in some transformed feature space, but you never compute that space explicitly.

The **RBF (radial basis function)** kernel is the usual default:

```
K(x, z) = exp(−γ ‖x − z‖²)
```

It measures similarity: 1 for identical points, falling towards 0 with distance. Its feature space is infinite-dimensional, yet each
kernel value is a single cheap computation.

```python
from sklearn.svm import SVC

clf = SVC(kernel="rbf", C=1e6).fit(X, y)     # X, y: the rings; 100% training accuracy
```

Other built-in kernels: `"poly"` (polynomial features of a chosen degree) and `"sigmoid"`. RBF is the default (`kernel="rbf"`).

## gamma: how far one point's influence reaches

γ sets the width of each RBF bump:

- **Small γ:** wide bumps. Each support vector influences far away, so the boundary is very smooth, possibly too smooth (underfit).
- **Large γ:** narrow bumps. Each support vector influences only its neighbourhood, so the boundary can wrap tightly around single
  points (overfit).

On a 70/30 split of the rings (70 training points, `random_state=0`, default C = 1):

| gamma | Train accuracy | Test accuracy | Support vectors |
|---|---|---|---|
| 0.1 | 56% | 50% | 68 |
| 1 | 100% | 100% | 17 |
| 10 | 100% | 100% | 36 |
| 100 | 100% | 100% | 57 |

With C = 1, γ = 0.1 is too smooth to bend around the inner ring. (With C = 100 it scores 100%, so the two settings interact.) The rings are so cleanly separated that large γ still scores perfectly, but the
rising support-vector count shows the boundary growing more complicated: more points are needed to describe it. On noisier data,
that complexity turns into overfitting.

scikit-learn's default, `gamma="scale"`, uses 1 / (n_features × variance of X). For the rings data that is about 1.84, which lands in
the good range.

## Tune C and gamma together

C and γ interact. Large γ with large C memorises the training set. Search them on a logarithmic grid:

```python
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
grid = GridSearchCV(make_pipeline(StandardScaler(), SVC()),
                    {"svc__C": [0.1, 1, 10, 100], "svc__gamma": [0.001, 0.01, 0.1, 1]}, cv=5)
```

The RBF kernel works with distances, so **scale the features first**. Lesson 5 shows how much that matters.
