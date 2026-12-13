---
id: w04-06-eigenvectors-change-of-basis
title: "Eigenvectors and change of basis"
week: 4
order: 6
minutes: 55
objectives:
  - express a vector's coordinates in a different basis, and convert back
  - define eigenvectors and eigenvalues, geometrically and as $A\mathbf{v} = \lambda\mathbf{v}$
  - compute them with NumPy (`eig`, and `eigh` for symmetric matrices)
  - find the dominant eigenvector by power iteration
  - use the covariance matrix's eigenvectors for PCA, and connect it to embeddings
sources:
  - {id: mml-book, scope: "4.2 Eigenvalues and Eigenvectors (and 4.4 eigendecomposition, 10.1-10.2 PCA for later)", page: 111}
  - {id: yt-3b1b-essence-linear-algebra, scope: "Chapter 13: change of basis (transcript 3b1b-linalg-13); chapter 14: eigenvectors and eigenvalues (transcript 3b1b-linalg-14)"}
verified: true
---
# Eigenvectors and change of basis

The last math lesson of the refresher ties week 3's matrices to week 4's statistics. Eigenvectors answer
the question "which directions does this matrix simply stretch?" For a covariance matrix, those
directions are the directions in which the data varies most. That's **PCA**, the classic tool for
compressing and visualising high-dimensional data such as text embeddings.

## Change of basis

Coordinates are always relative to a **basis**. The usual basis is $\mathbf{e}_1 = (1, 0)$ and
$\mathbf{e}_2 = (0, 1)$, so $\mathbf{v} = (3, 2)$ means "3 of $\mathbf{e}_1$ plus 2 of $\mathbf{e}_2$".

Pick different basis vectors, say $\mathbf{b}_1 = (1, 1)$ and $\mathbf{b}_2 = (-1, 1)$, as the columns of a
matrix $B$. If $\mathbf{c}$ are the coordinates in the new basis, the same vector is

$$\mathbf{v} = B\,\mathbf{c} \quad\Longleftrightarrow\quad \mathbf{c} = B^{-1}\mathbf{v}$$

```python
import numpy as np
B = np.array([[1.0, -1.0],
              [1.0,  1.0]])        # columns are b1, b2
v = np.array([3.0, 2.0])
c = np.linalg.solve(B, v)          # [2.5, -0.5]: v = 2.5*b1 - 0.5*b2
B @ c                              # back to [3., 2.]
```

(`np.linalg.solve(B, v)` computes $B^{-1}\mathbf{v}$ without forming the inverse, which is faster and more
accurate.) The vector didn't move; only the language describing it changed. A good choice of basis can
make a problem much simpler, and eigenvectors are often that choice.

## Eigenvectors and eigenvalues

Most vectors get knocked off their line (their **span**) when a matrix acts on them. An **eigenvector**
of a square matrix $A$ stays on its line; it's only scaled, by its **eigenvalue** $\lambda$:

$$A\mathbf{v} = \lambda\mathbf{v}, \qquad \mathbf{v} \ne \mathbf{0}$$

Example: $A = \begin{bmatrix} 3 & 1 \\ 0 & 2 \end{bmatrix}$.

- $\mathbf{v} = (1, 0)$: $A\mathbf{v} = (3, 0) = 3\mathbf{v}$, so $\lambda = 3$.
- $\mathbf{v} = (-1, 1)$: $A\mathbf{v} = (-2, 2) = 2\mathbf{v}$, so $\lambda = 2$.
- $\mathbf{v} = (0, 1)$: $A\mathbf{v} = (1, 2)$, which isn't a multiple of $(0, 1)$, so it's not an eigenvector.

Any nonzero multiple of an eigenvector is also one, so software returns **unit-length** eigenvectors
(possibly with the sign flipped). To find eigenvalues by hand: $A\mathbf{v} = \lambda\mathbf{v}$ means
$(A - \lambda I)\mathbf{v} = \mathbf{0}$ has a nonzero solution, which happens exactly when
$\det(A - \lambda I) = 0$. Here that's $(3 - \lambda)(2 - \lambda) = 0$.

```python
A = np.array([[3.0, 1.0], [0.0, 2.0]])
vals, vecs = np.linalg.eig(A)       # vals [3., 2.]; vecs' COLUMNS are the eigenvectors
A @ vecs[:, 1], vals[1] * vecs[:, 1]   # equal
```

Eigenvalues can be negative (a flip), zero (a direction squashed flat, so $A$ has no inverse), or complex
(a rotation has no real direction that stays put).

### Symmetric matrices are the friendly case

If $A = A^T$ (covariance matrices always are), the eigenvalues are real and the eigenvectors can be chosen
**perpendicular**, forming an orthonormal basis. Use `np.linalg.eigh` for these: it's faster, more
accurate, and returns eigenvalues in **ascending** order.

$$C = \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}: \quad \lambda = 3 \text{ along } \tfrac{1}{\sqrt 2}(1, 1), \qquad \lambda = 1 \text{ along } \tfrac{1}{\sqrt 2}(1, -1)$$

### The eigenbasis makes a matrix diagonal

Put the eigenvectors in the columns of $P$ and the eigenvalues on the diagonal of $D$. Then
$A = P D P^{-1}$: change into the eigenbasis, scale each axis, change back. This needs $n$ independent eigenvectors
for an $n \times n$ matrix. Symmetric matrices always have them, but week 3's shear $\begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix}$
has only one eigenvector direction, so $P$ has no inverse. When it works, it makes powers
cheap, $A^k = P D^k P^{-1}$, which is how the long-run behaviour of repeated processes is analysed.

## Power iteration

Apply $A$ over and over to a random vector (normalising each time so it doesn't blow up). The component
along the eigenvector with the largest $|\lambda|$ grows fastest, so the vector turns towards it:

```python
def power_iteration(A, steps=100, seed=0):
    v = np.random.default_rng(seed).normal(size=A.shape[0])
    for _ in range(steps):
        v = A @ v
        v = v / np.linalg.norm(v)
    return v @ A @ v, v              # eigenvalue estimate (v has unit length), eigenvector
```

On $C$ above this converges to $\lambda = 3$ and $\pm\frac{1}{\sqrt 2}(1, 1)$. It only settles if one
eigenvalue is strictly the largest in size; a 90° rotation, for example, just keeps turning the vector. Google's original PageRank was
power iteration on the web's link matrix, and it only needs matrix-vector products, which is why it
scales to huge matrices.

## PCA: eigenvectors of the covariance matrix

For data $X$ (rows = examples, columns = features), the **covariance matrix** $C$ generalises variance:
$C_{jk}$ is the covariance between features $j$ and $k$ (the diagonal holds each feature's variance).
Its eigenvectors are the **principal components**: perpendicular directions ordered by how much the data
varies along them, and each eigenvalue *is* the variance along its direction.

```python
def pca(X, k):
    Xc = X - X.mean(axis=0)                     # centre each feature
    C = np.cov(Xc, rowvar=False)                # (d, d) covariance matrix
    vals, vecs = np.linalg.eigh(C)              # ascending order
    order = np.argsort(vals)[::-1][:k]          # the k largest
    return Xc @ vecs[:, order]                  # coordinates in the top-k eigenbasis
```

That last line is a change of basis (the eigenvectors are orthonormal, so $P^{-1} = P^T$) that then keeps
only the $k$ most important coordinates.

**Why an AI engineer cares:** text embeddings (weeks 7 and 9) have hundreds or thousands of
dimensions. PCA to 2-D is the quickest way to plot them and see whether similar documents cluster.
The ratio of the top eigenvalues to their total tells you how much of the variance a few directions
capture. Libraries such as scikit-learn compute the same thing through the SVD, a close relative of the
eigendecomposition.

## Summary

- Change of basis: $\mathbf{v} = B\mathbf{c}$ and $\mathbf{c} = B^{-1}\mathbf{v}$; same vector, new coordinates.
- $A\mathbf{v} = \lambda\mathbf{v}$: eigenvectors keep their direction, eigenvalues are the scale factors; $\det(A - \lambda I) = 0$.
- `np.linalg.eig` in general; `eigh` for symmetric matrices (real, perpendicular, ascending); eigenvectors are the columns.
- $A = PDP^{-1}$ (if $A$ has $n$ independent eigenvectors): in the eigenbasis the matrix just scales.
- Power iteration finds the dominant eigenvector with only matrix-vector products.
- PCA = eigenvectors of the covariance matrix; eigenvalues are the variances along them.

**Read next:** MML section 4.2; 3Blue1Brown chapters 13 and 14 (transcripts in the library).
