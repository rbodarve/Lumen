---
id: w03-02-vectors-norms-dot-product
title: "Vectors: length, distance and the dot product"
week: 3
order: 2
minutes: 45
objectives:
  - compute the L1 and L2 norm of a vector and the distance between two vectors
  - compute a dot product and explain its sign
  - use cosine similarity, and choose between it and a distance
  - recognise the dot product inside a prediction
sources:
  - {id: dlai-slides-math, scope: "C1_W3.pdf p. 6-35 (vectors, norms, direction), p. 48-56 (distances), p. 70-130 (dot product)"}
verified: false
---
# Vectors: length, distance and the dot product

Machine learning turns everything into lists of numbers: a house, a word, a photo. Such a list is a **vector**. This lesson covers
three operations on vectors: how long is one, how far apart are two, and do two point the same way? Search engines and language
models use exactly these operations.

## A vector is a list, and an arrow

The vector $u = (5, 12)$ has two **components**. You can see it as the point (5, 12), or as the arrow from the origin to that
point. With three components the arrow lives in space. With 768 components nobody can draw it, but every formula below still works.

## Length: two norms

A **norm** measures the length of a vector.

- **L2 norm** (straight line, by helicopter): $|u|_2 = \sqrt{5^2 + 12^2} = \sqrt{169} = 13$. This is the theorem of Pythagoras.
- **L1 norm** (along the streets, by taxi): $|u|_1 = |5| + |12| = 17$.

If nobody says which norm, "length" means L2. The L1 norm is never smaller than the L2 norm. Both return in week 4 as two ways to
keep the weights of a model small.

The **direction** of an arrow is its angle: $\tan\theta = 12/5$, so $\theta \approx 67.4°$. In code, use `math.atan2(y, x)` and not
`math.atan(y / x)`. For the vector (−5, 5), `atan` gives −45° but the arrow points to 135°. The division loses the information
about which side the arrow is on, and it fails when x = 0.

## Distance

The distance between two vectors is the norm of their difference. Take $u = (2, 1)$ and $v = (5, 5)$:

- the difference is $v - u = (3, 4)$;
- the L2 distance is $\sqrt{3^2 + 4^2} = 5$;
- the L1 distance is $3 + 4 = 7$.

The order does not matter, because $u - v$ has the same length as $v - u$.

## The dot product

You buy 3 notebooks, 2 pens and 5 folders. The prices are 40, 15 and 8 pesos. The total is

$$3 \cdot 40 + 2 \cdot 15 + 5 \cdot 8 = 190$$

You multiplied matching components and added the results. That is the **dot product** of the quantities and the prices, written
$u \cdot v$ or $\langle u, v \rangle$. Both vectors must have the same number of components. The result is one number, not a vector.

A vector's dot product with itself is its squared length: $\langle u, u \rangle = |u|_2^2$. For (5, 12) this is 25 + 144 = 169.

**A prediction is a dot product.** Linear regression computes $w \cdot x + b$: each input times its weight, added up, plus a
constant. One unit of a neural network does the same and then applies a simple function.

## What the sign says

The dot product also has a geometric form:

$$\langle u, v \rangle = |u|\,|v| \cos\theta$$

Here $\theta$ is the angle between the arrows. Lengths are never negative, so the sign comes from the cosine:

| Dot product | Angle | Meaning |
|---|---|---|
| positive | less than 90° | roughly the same direction |
| 0 | 90° | **orthogonal**: perpendicular |
| negative | more than 90° | roughly opposite directions |

With $u = (4, 2)$: the dot product with (1, 3) is 10, with (−1, 2) it is 0, and with (−3, 1) it is −10.

The formula has a picture. Let $|u| \cos\theta$ be the length of the shadow of $u$ on the line through $v$. The dot product is that
shadow times the length of $v$.

## Cosine similarity

Divide by the lengths, and only the direction is left:

$$\cos\theta = \frac{\langle u, v \rangle}{|u|\,|v|}$$

This is the **cosine similarity**. It lies between −1 (opposite) and 1 (same direction).

Count three words (*goal*, *team*, *recipe*) in three texts:

| Text | Counts |
|---|---|
| A: short match report | (3, 1, 0) |
| B: long match report | (6, 2, 0) |
| C: cooking club news | (0, 1, 4) |

| Pair | L2 distance | Cosine similarity |
|---|---|---|
| A and B | 3.16 | 1.00 |
| A and C | 5.00 | 0.08 |

B is simply twice as long as A. The cosine ignores the length and says that the topic is the same. This is why semantic search
often compares texts by cosine similarity.

The reverse is also true: cosine hides real differences in size. A customer who buys (1, 1) and one who buys (100, 100) have cosine
similarity 1. If the amount matters, use a distance.

```python
import numpy as np

A = np.array([3, 1, 0])
C = np.array([0, 1, 4])
print(A @ C)                                                   # dot product: 1
print(np.linalg.norm(A - C))                                   # L2 distance: 5.0
print(A @ C / (np.linalg.norm(A) * np.linalg.norm(C)))         # cosine similarity: 0.0767
```

In NumPy, `A * C` multiplies component by component and returns a vector. Use `A @ C` for the dot product.

**A note on the slides.** Page 56 writes cos(θ) next to the name "cosine distance". In most libraries, cosine *distance* means
**1 − cos θ**. So a similar pair has a similarity near 1 and a distance near 0. Always check which one a library returns. If you
mix them up, your search returns the worst results first.

The cosine is not defined for the zero vector, because you would divide by 0. Code must handle that case.

## Summary

- L2 norm: square root of the sum of squares. L1 norm: sum of the absolute values.
- Distance = norm of the difference.
- Dot product: multiply matching components and add. Positive, zero or negative tells you about the angle.
- Cosine similarity compares directions and ignores length. Cosine distance is 1 minus it.
