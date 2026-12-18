---
id: w05-05-backpropagation
title: "Backpropagation"
week: 5
order: 5
minutes: 50
objectives:
  - compute the gradients of a network with one hidden layer by hand
  - write the backward pass as matrix products, with the correct shapes
  - check a gradient numerically with the two-sided difference
  - say why the forward pass keeps a cache
sources:
  - {id: dlai-slides-dls, scope: "C1_W3.pdf p. 26-33 (gradient descent for neural networks, backpropagation intuition); C1_W4.pdf p. 13-18, 23 (forward and backward functions); C2_W1.pdf p. 33-40 (gradient checking)"}
verified: false
---
# Backpropagation

Gradient descent needs the derivative of the cost with respect to every weight. A network can have millions of weights.
**Backpropagation** computes all these derivatives in one pass backwards through the network. The cost of this pass is about two
forward passes, not one forward pass per weight.

## The idea: the chain rule, layer by layer

The network computes a chain: $X \to Z^{[1]} \to A^{[1]} \to Z^{[2]} \to A^{[2]} \to \text{loss}$. The chain rule says: the
derivative with respect to an early quantity is the product of the derivatives along the chain. Backpropagation starts at the loss and
walks back. Each step reuses the result of the step before it.

We write $dZ$ for $\partial J / \partial Z$, $dW$ for $\partial J / \partial W$, and so on. This is the notation of the slides.

## The six equations for one hidden layer

The network has a hidden layer with activation $g^{[1]}$ and a sigmoid output with log loss. The examples are the **columns** of $X$,
and there are $m$ of them. The cost $J$ is the mean loss.

$$dZ^{[2]} = A^{[2]} - Y$$
$$dW^{[2]} = \tfrac{1}{m}\, dZ^{[2]} A^{[1]T} \qquad db^{[2]} = \tfrac{1}{m} \textstyle\sum_{\text{columns}} dZ^{[2]}$$
$$dZ^{[1]} = W^{[2]T} dZ^{[2]} \odot g^{[1]\prime}(Z^{[1]})$$
$$dW^{[1]} = \tfrac{1}{m}\, dZ^{[1]} X^{T} \qquad db^{[1]} = \tfrac{1}{m} \textstyle\sum_{\text{columns}} dZ^{[1]}$$

Read them as three moves, which repeat in every layer:

1. **Into the weights:** $dW = dZ \cdot (\text{input of the layer})^T / m$. A weight gets a large gradient if its input was large.
2. **Into the bias:** $db$ = the mean of $dZ$ over the examples.
3. **Back to the layer before:** multiply by $W^T$, then multiply element by element ($\odot$) by the slope of the activation.

The first line is the same as in logistic regression (lesson 2). The sigmoid and the log loss together give the short form $A - Y$.

## A worked example

Take one example $x = (1, 2)$ with $y = 1$, a tanh hidden layer with two neurons, and these weights (all biases 0):

$$W^{[1]} = \begin{bmatrix} 0.5 & -0.5 \\ 1 & 0 \end{bmatrix} \qquad W^{[2]} = \begin{bmatrix} 1 & -1 \end{bmatrix}$$

**Forward.** $Z^{[1]} = (-0.5,\ 1)$, $A^{[1]} = \tanh Z^{[1]} = (-0.4621,\ 0.7616)$, $Z^{[2]} = -0.4621 - 0.7616 = -1.2237$,
$A^{[2]} = \sigma(-1.2237) = 0.2273$. The network says 23% for an example of class 1. The loss is $-\ln 0.2273 = 1.48$.

**Backward** ($m = 1$):

| Step | Computation | Result |
|---|---|---|
| $dZ^{[2]}$ | $0.2273 - 1$ | $-0.7727$ |
| $dW^{[2]}$ | $dZ^{[2]} \cdot A^{[1]T}$ | $(0.3571,\ -0.5885)$ |
| $W^{[2]T} dZ^{[2]}$ | $(1, -1) \cdot (-0.7727)$ | $(-0.7727,\ 0.7727)$ |
| $g'(Z^{[1]})$ | $1 - A^{[1]2}$ | $(0.7864,\ 0.4200)$ |
| $dZ^{[1]}$ | element by element | $(-0.6077,\ 0.3245)$ |
| $dW^{[1]}$ | $dZ^{[1]} \cdot x^T$ | $\begin{bmatrix} -0.6077 & -1.2154 \\ 0.3245 & 0.6490 \end{bmatrix}$ |

Check the signs. Gradient descent subtracts the gradient. So $W^{[2]}_{11}$ gets smaller: its neuron has a negative activation,
and a smaller weight times a negative number raises $Z^{[2]}$. The prediction moves towards 1, as it should.

The second neuron has $1 - A^2 = 0.42$. It is already partly flat, so it passes back less than half of the signal. This is the
saturation from lesson 4, now in numbers.

## Shapes tell you when you are wrong

A gradient always has the shape of the thing it belongs to:

| Quantity | Shape |
|---|---|
| $W^{[l]}$ and $dW^{[l]}$ | $(n^{[l]},\ n^{[l-1]})$ |
| $b^{[l]}$ and $db^{[l]}$ | $(n^{[l]},\ 1)$ |
| $Z^{[l]}$, $A^{[l]}$, $dZ^{[l]}$, $dA^{[l]}$ | $(n^{[l]},\ m)$ |

If $dW$ has the wrong shape, a transpose is missing or is in the wrong place. Use `keepdims=True` when you sum $dZ$ over the examples.
Then $db$ has the shape $(n, 1)$ and not $(n,)$.

## The cache

Every backward equation needs values from the forward pass: $A^{[1]}$ for $dW^{[2]}$, $Z^{[1]}$ for the slope, $X$ for $dW^{[1]}$.
So the forward function of each layer stores its input and its $Z$ in a **cache**. The backward function of the same layer reads
it (C1_W4.pdf p. 14).

This is why training needs much more memory than prediction. For prediction, a layer's activations can be thrown away as soon as the
next layer has used them. For training, the activations of every layer stay in memory until the backward pass reaches them.

## Gradient checking

A backward pass with a bug often still makes the cost go down, only more slowly. You will not see the bug in the cost curve. So compare
your gradient with a numerical one:

$$\frac{\partial J}{\partial \theta_i} \approx \frac{J(\theta + \varepsilon e_i) - J(\theta - \varepsilon e_i)}{2\varepsilon}$$

Here $\theta$ is all parameters put into one long vector, and $e_i$ changes only the parameter $i$. This **two-sided** difference
has an error of order $\varepsilon^2$. The one-sided difference $(J(\theta + \varepsilon e_i) - J(\theta)) / \varepsilon$ has an
error of order $\varepsilon$, which is much larger.

Compare the two gradient vectors with a relative difference:

$$\text{diff} = \frac{\lVert g_{\text{num}} - g \rVert}{\lVert g_{\text{num}} \rVert + \lVert g \rVert}$$

With $\varepsilon = 10^{-7}$, the slides give these rules: about $10^{-7}$ is fine, about $10^{-5}$ needs a careful look, about
$10^{-3}$ means a bug. For the worked example above, the difference is $4 \times 10^{-9}$.

Rules for the practice (C2_W1.pdf p. 40):

- Use it only to debug. It needs two forward passes per parameter, which is far too slow for training.
- If the check fails, look at which entries differ. If only the $db$ entries are wrong, the bug is in the bias code.
- Include the regularization term in $J$ if your gradient includes it.
- Switch off dropout during the check, because dropout changes $J$ randomly between the two evaluations.
- Use float64. In float32, $\varepsilon = 10^{-7}$ is smaller than the rounding error of $J$, and the check gives noise.

## In PyTorch

You will rarely write the backward pass yourself. PyTorch records the forward computations and runs the chain rule for you:

```python
import torch

x = torch.tensor([[1.0], [2.0]])
W1 = torch.tensor([[0.5, -0.5], [1.0, 0.0]], requires_grad=True)
W2 = torch.tensor([[1.0, -1.0]], requires_grad=True)
a2 = torch.sigmoid(W2 @ torch.tanh(W1 @ x))
loss = -torch.log(a2).sum()            # y = 1
loss.backward()                        # backpropagation
print(W1.grad)                         # [[-0.6077, -1.2154], [0.3245, 0.6490]]
```

The numbers are those of the table. Writing the pass once by hand still pays off. You learn why activations fill the GPU memory, why
saturated layers learn slowly, and what a shape error in a custom layer means.

## A note on the slides

C1_W4.pdf p. 23 has three faults in the backward box. $dZ^{[L-1]}$ multiplies by $dW^{[L]T}$, and $dZ^{[1]}$ also multiplies by
$dW^{[L]T}$. Both must use the weights: $W^{[L]T}$ and $W^{[2]T}$. The last $dW^{[1]}$ uses $A^{[1]T}$. It must use the input of the
first layer: $A^{[0]T} = X^T$. The equations on C1_W3.pdf p. 33 are the correct form for two layers.

## Summary

- Backpropagation applies the chain rule from the loss back to the first layer and reuses each step.
- Per layer: $dW = dZ\, A_{\text{prev}}^T / m$, $db$ = mean of $dZ$, $dZ_{\text{prev}} = W^T dZ \odot g'(Z_{\text{prev}})$.
- With a sigmoid output and log loss, $dZ^{[L]} = A^{[L]} - Y$.
- Each gradient has the shape of its parameter.
- The forward pass keeps a cache. This is why training needs more memory than prediction.
- Check a new backward pass with the two-sided difference, in float64.
