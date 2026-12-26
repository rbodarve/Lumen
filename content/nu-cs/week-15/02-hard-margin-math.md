---
id: w15-02-hard-margin-math
title: "Hard-margin SVM by hand: the street, its width and the optimisation"
week: 15
order: 2
minutes: 40
objectives:
  - write the decision boundary and the two margin lines as w·x + b = 0 and w·x + b = ±1
  - derive the margin width 2/‖w‖ from the distance between parallel lines
  - state the hard-margin optimisation problem and its constraints
  - solve the crocodile example and read the solution through the dual (α values)
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/Support Vector Machine - Math.pdf (hard margin SVM: decision boundary, the street, distance between parallel lines)"}
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/Support Vector Machine.pdf (important terminologies: support vectors, hyperplane, margin, maximum margin)"}
verified: false
---
# Hard-margin SVM by hand: the street, its width and the optimisation

The SVM math deck draws the boundary, then two parallel lines on either side of it. It calls the space between them a **street** or
highway. The support vectors stand on the kerbs. This lesson turns that picture into an optimisation problem and solves it for the
six reptiles from lesson 1.

## Three parallel lines

Lesson 1 noted that ax + by + c = 0 and any multiple of it describe the same line. The SVM uses that freedom to fix a scale. It
chooses w and b so that the support vectors give exactly ±1:

| line | equation | role |
|:--|:--|:--|
| boundary (hyperplane) | w·x + b = 0 | the classifier |
| positive kerb | w·x + b = +1 | closest alligators lie here |
| negative kerb | w·x + b = −1 | closest crocodiles lie here |

All three lines share the same w, so they are parallel. With this scale the classification rule becomes a pair of constraints:

  w·x + b ≥ +1 for every alligator, w·x + b ≤ −1 for every crocodile.

With labels yᵢ ∈ {+1, −1} both fit in one line:

  **yᵢ (w·xᵢ + b) ≥ 1 for every i.**

## How wide is the street?

The deck uses the distance formula for two parallel lines a·x + b·y + c₁ = 0 and a·x + b·y + c₂ = 0:

  distance = |c₁ − c₂| / √(a² + b²).

For example, x − 2y + 2 = 0 and x − 2y − 3 = 0 are |2 − (−3)| / √5 ≈ 2.236 apart. Apply it to the kerbs w·x + b − 1 = 0 and
w·x + b + 1 = 0. The constants differ by 2, so

  **margin = 2 / ‖w‖.**

A wide street means a short weight vector. Week 14 lesson 2 reached the same result from point-to-plane distances.

The deck's own example has eight animals: alligators (1, 4), (2, 5), (3, 5), (3, 4) and crocodiles (6, 1), (4, 0), (5, 2), (5, 1). It
gives w = (−0.5, 0.5) and b = 0.5, so the margin is 2/√0.5 ≈ 2.828. `SVC` finds the same answer, with support vectors (3, 4) and
(5, 2).

## The optimisation problem

Maximising 2/‖w‖ is the same as minimising ‖w‖, and the square is easier to differentiate. The hard-margin SVM is

  minimise ½‖w‖²  subject to  yᵢ (w·xᵢ + b) ≥ 1 for all i.

This is a **quadratic programme**: a quadratic objective with linear constraints. It has one global minimum, so there are no bad local
minima to worry about. The deck states the problem and leaves the solving to software.

## Solving the reptile example

A linear `SVC` with a very large C behaves as a hard-margin SVM:

```python
import numpy as np
from sklearn.svm import SVC

X = np.array([[3, 7], [4, 8], [2, 6], [9, 3], [9, 2], [7, 2]], float)
y = np.array([1, 1, 1, -1, -1, -1])
m = SVC(kernel="linear", C=1e6).fit(X, y)
print(m.coef_, m.intercept_)       # ≈ [[-0.2222  0.2222]] [0.1111]
```

The exact solution is w = (−2/9, 2/9) and b = 1/9; the solver stops within a small tolerance of it. Multiply by 9 to get integer coefficients:

  boundary −2x₁ + 2x₂ + 1 = 0, kerbs −2x₁ + 2x₂ + 1 = ±9.

The boundary is the line x₂ = x₁ − 0.5. The margin is 2/‖w‖ = 9/√2 ≈ **6.36**. Check the constraint values yᵢ(w·xᵢ + b):

| point | class | w·x + b |
|:--|:--|--:|
| (3, 7) | alligator | +1.000 |
| (4, 8) | alligator | +1.000 |
| (2, 6) | alligator | +1.000 |
| (9, 3) | crocodile | −1.222 |
| (9, 2) | crocodile | −1.444 |
| (7, 2) | crocodile | −1.000 |

All three alligators lie on the positive kerb; the alligators happen to sit on a line parallel to x₂ = x₁. Only one crocodile, (7, 2),
touches the negative kerb.

## The dual view: who holds the street up?

Solving the problem with Lagrange multipliers gives one αᵢ ≥ 0 per training point. Two facts come out of the maths:

  w = Σ αᵢ yᵢ xᵢ  and  Σ αᵢ yᵢ = 0.

A point with αᵢ = 0 contributes nothing to w. Those with αᵢ > 0 are the support vectors. scikit-learn stores αᵢyᵢ in `dual_coef_`:

```python
print(m.support_vectors_)    # [[7. 2.] [4. 8.] [2. 6.]]
print(m.dual_coef_)          # [[-0.0494  0.0124  0.0371]]
print(m.dual_coef_ @ m.support_vectors_)   # ≈ [[-0.2222  0.2222]]  = w
```

The three α·y values sum to zero, and their weighted sum of points rebuilds w exactly. Notice that (3, 7) is **not** listed, although
it lies on the kerb with score exactly +1. Two alligators already fix the kerb's position; a third point on the same line is not needed,
so the solver gives it α = 0. (The best w is unique, but the α values need not be: another solver could share the weight differently.) "Lies on the margin" and "is a support vector" usually coincide, but not always.

The dual also explains kernels. The data enters the dual only through dot products xᵢ·xⱼ, and a kernel replaces those (week 14 lesson 4).

## Common mistakes

- Using the margin as 1/‖w‖. That is the half-width, from the boundary to one kerb.
- Expecting `SVC`'s default C = 1 to give the hard-margin answer. On this data it happens to agree; with an outlier it does not
  (lesson 3).
- Reading `dual_coef_` as α. It holds αᵢyᵢ, so crocodiles' values are negative.
