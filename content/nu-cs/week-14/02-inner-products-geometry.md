---
id: w14-02-inner-products-geometry
title: "Inner products and geometry: lengths, angles, hyperplanes and the distance to a boundary"
week: 14
order: 2
minutes: 40
objectives:
  - compute dot products, vector lengths and angles, and recognise orthogonal vectors
  - state the four properties that define an inner product, and apply them to matrices
  - describe a hyperplane w·x + b = 0 and the role of the normal vector w
  - compute the signed distance from a point to a hyperplane, the quantity SVMs maximise
sources:
  - {id: nu-ccmaclrl, scope: "7 - Support Vector Machine/innerproduct-print.pdf (9.1 dot product, 9.2 definition, 9.3-9.5 examples)"}
verified: false
---
# Inner products and geometry: lengths, angles, hyperplanes and the distance to a boundary

Support vector machines are geometry: they look for the boundary that stays as far as possible from both classes. "Far" needs
lengths and distances, and those come from the dot product. The course's reading on inner products covers the algebra. This lesson
covers the same ground and then adds the one formula the SVM lessons need: the distance from a point to a hyperplane.

## The dot product

Multiply corresponding entries and add. The reading's example:

```
x = (2, −3),  y = (5, 1)       x · y = xᵀy = 2·5 + (−3)·1 = 7
```

In NumPy: `x @ y` or `np.dot(x, y)`.

**Length** comes from the dot product of a vector with itself (Pythagoras):

```
‖x‖ = √(xᵀx)        ‖(3, 4)‖ = √(9 + 16) = 5
```

**Angle**: `xᵀy = ‖x‖ ‖y‖ cos θ`. The reading's example, x = (2, −3) and y = (3, 2):

```
cos θ = (2·3 + (−3)·2) / (√13 · √13) = 0 / 13 = 0    ⟹    θ = 90°
```

A zero dot product means the vectors are **orthogonal** (perpendicular). This is the same fact as week 10's normal equation: the
residuals were orthogonal to every column of X.

## Inner products in general

The reading generalises the dot product to an **inner product** ⟨v, w⟩: any rule that turns two vectors into a number and satisfies:

1. ⟨v, v⟩ ≥ 0, and = 0 only for v = 0 (positivity);
2. ⟨v, w⟩ = ⟨w, v⟩ (symmetry);
3. ⟨u + v, w⟩ = ⟨u, w⟩ + ⟨v, w⟩ (additivity);
4. ⟨αv, w⟩ = α⟨v, w⟩ (scaling).

Any rule with these properties gives lengths, angles and a Pythagorean theorem that behave like the familiar ones. The reading's
examples:

- **Euclidean space:** ⟨x, y⟩ = xᵀy.
- **Matrices:** multiply corresponding entries and add. For A = [[2, −1, 3], [5, 0, 4]] and B = [[1, 3, 8], [0, 1, −2]], ⟨A, B⟩ =
  2 − 3 + 24 + 0 + 0 − 8 = **15**. It is the ordinary dot product of the matrices flattened into vectors (`(A * B).sum()`).
- **Polynomials:** evaluate both at fixed points and take the dot product of the values. Use more points than the degree, or a
  nonzero polynomial could get length 0.

This generality is the seed of the **kernel trick** in lesson 4. An SVM only ever uses inner products between data points. Replace
the dot product with another valid inner product, computed in a richer feature space, and the same algorithm draws curved
boundaries.

## Hyperplanes

A linear classifier's boundary is the set of points where a linear score is zero:

```
w · x + b = 0
```

In 2-D that is a line, in 3-D a plane, in p dimensions a **hyperplane**. Two facts:

- **w is perpendicular to the hyperplane.** Take two points x₁ and x₂ on it. Then w·x₁ + b = 0 = w·x₂ + b, so w·(x₁ − x₂) = 0. The
  vector w is orthogonal to every direction lying in the hyperplane. It is the hyperplane's **normal vector**.
- **The sign of w·x + b says which side x is on.** This is the score logistic regression put into a sigmoid in week 11.

## Distance from a point to a hyperplane

The signed distance from a point p to the hyperplane is

```
distance = (w · p + b) / ‖w‖
```

Example: w = (3, 4), b = −10, p = (4, 3). Then w·p + b = 12 + 12 − 10 = 14, ‖w‖ = 5, and the distance is **2.8**.

Dividing by ‖w‖ matters. Doubling w and b describes the same hyperplane, and it doubles the raw score w·p + b. The distance stays
2.8. So the raw score is a distance only after dividing by ‖w‖.

## Why this is the SVM's starting point

An SVM scales w and b so that the closest points of each class have score exactly +1 or −1. Those points then sit at distance
1/‖w‖ from the boundary, and the gap between the classes, the **margin**, is 2/‖w‖. Making the margin as wide as possible is the same
as making ‖w‖ as small as possible. Lesson 3 shows this on data.
