---
id: w03-05-vectors
title: "Vectors: dot products, norms and similarity"
week: 3
order: 5
minutes: 45
objectives:
  - see a vector both as an arrow and as a list of numbers, and add and scale them
  - explain linear combinations, span and linear independence
  - compute dot products, norms and distances with NumPy
  - measure similarity with the cosine of the angle, the core of embedding search
sources:
  - {id: yt-3b1b-essence-linear-algebra, scope: "Chapters 1-2 (vectors; linear combinations, span and basis) and the dot-product chapter"}
  - {id: mml-book, scope: "2.4-2.6 Vector spaces, linear independence, basis and rank", page: 41}
  - {id: mml-book, scope: "3.1-3.4 Norms, inner products, lengths and distances, angles", page: 77}
verified: true
---
# Vectors: dot products, norms and similarity

You're comfortable with maths, so this lesson focuses on two things: the **intuition** (what the
operations mean geometrically, which 3Blue1Brown animates beautifully) and the **NumPy** you'll use
all course. The payoff is at the end: the same dot product powers how AI systems measure how similar
two pieces of text are.

## Two views of a vector

A vector is **an arrow** with direction and length, and also **a list of numbers**, its coordinates.
In ML the second view dominates: a data point with 3 features is a vector in 3-D, a 28x28 image is a vector
in 784-D, and an LLM embedding of a sentence might be a vector in 1,024-D. You can't picture 1,024
dimensions, but the operations work exactly as they do in 2-D, which is why building the 2-D intuition pays off.

```python
import numpy as np
v = np.array([3.0, 4.0])
w = np.array([1.0, -2.0])

v + w        # [ 4.  2.]   add component by component: put the arrows tip to tail
2 * v        # [ 6.  8.]   scaling stretches the arrow
-v           # [-3. -4.]   flips it around
```

## Linear combinations, span and independence

A **linear combination** of vectors is any sum of scaled copies, `a*v + b*w`. The set of everything
you can reach this way is their **span**. Two vectors in 2-D that don't lie on the same line span the
whole plane; two vectors on the same line (including opposite ones) only span that line.

Vectors are **linearly independent** if none of them is a combination of the others, so each adds a
genuinely new direction. A **basis** is an independent set that spans the space; the number of vectors in
it is the **dimension**. The standard basis of 2-D is `[1, 0]` and `[0, 1]`, and `[3, 4]` means
"3 of the first plus 4 of the second".

In data terms: if one feature is an exact combination of others (say `total = a + b`), it adds no new
information. That redundancy (collinearity) causes real trouble for some models in week 5.

NumPy can tell you how many independent directions a set of vectors has: stack them as rows of a matrix
and ask for its **rank**:

```python
np.linalg.matrix_rank(np.array([[1, 2], [2, 4]]))   # 1: the second row is 2x the first
np.linalg.matrix_rank(np.array([[1, 2], [3, 4]]))   # 2: independent
```

## Length and distance: norms

The **norm** of a vector is its length. The usual one (Euclidean, "L2") is Pythagoras in any number of dimensions:

$$\lVert v \rVert_2 = \sqrt{v_1^2 + v_2^2 + \dots + v_n^2}$$

```python
np.linalg.norm(v)          # 5.0   (3-4-5 triangle)
np.linalg.norm(v, ord=1)   # 7.0   L1 norm: |3| + |4|, the "city-block" length
np.linalg.norm(v - w)      # the distance between the two points
v / np.linalg.norm(v)      # a unit vector: same direction, length 1
```

## The dot product

$$v \cdot w = \sum_i v_i w_i = \lVert v \rVert \, \lVert w \rVert \cos\theta$$

The first form is how you compute it; the second says what it **means**: it measures how much two vectors
point the same way, scaled by their lengths.

```python
v @ w             # -5.0   (@ is matrix/vector multiplication; np.dot(v, w) is the same)
```

- Positive: they point roughly the same way (angle under 90°).
- Zero: they're **perpendicular** (orthogonal).
- Negative: roughly opposite directions.

Note the difference: `v * w` is element-by-element (`[3, -8]`), while `v @ w` multiplies and sums (`-5`).

## Cosine similarity: comparing meaning

Divide the dot product by both lengths and you're left with only the angle:

$$\text{cos\_sim}(v, w) = \frac{v \cdot w}{\lVert v \rVert \, \lVert w \rVert}$$

It ranges from -1 (opposite) through 0 (unrelated) to 1 (same direction), and it **ignores length**.

This is how modern AI measures similarity of meaning. An embedding model turns each sentence into a vector
so that sentences with similar meaning point in similar directions. To find the documents most relevant
to a question (the "R" in RAG, week 9), you embed the question, compute its cosine similarity with every
document's vector, and take the top-k with `argsort` from lesson 2. That's genuinely most of the core idea:

```python
docs = np.array([[0.9, 0.1, 0.0],     # toy 3-D "embeddings"
                 [0.1, 0.8, 0.3],
                 [0.8, 0.2, 0.1]])
query = np.array([1.0, 0.0, 0.1])

sims = docs @ query / (np.linalg.norm(docs, axis=1) * np.linalg.norm(query))
np.argsort(sims)[::-1]      # [0 2 1]: documents 0 and 2 are closest to the query
```

`docs @ query` computes all the dot products at once, one per row. That's a preview of matrix-vector
multiplication, the topic of the next lesson.

## Summary

- Vectors are arrows and lists of numbers; add and scale element by element.
- Linear combinations reach a span; independent vectors each add a new direction; `matrix_rank` counts them.
- `np.linalg.norm(v)` is length (L2, or `ord=1`), `norm(v - w)` is distance, `v / norm(v)` a unit vector.
- `v @ w` is the dot product = ‖v‖‖w‖cos θ: positive means same way, 0 perpendicular, negative opposite.
- Cosine similarity compares direction only, and it's the engine of embedding search and RAG.

**Read next:** 3Blue1Brown chapters 1-2 and the dot-product chapter (online, or the transcripts offline),
then Mathematics for Machine Learning sections 2.4-2.6 and 3.1-3.4.
