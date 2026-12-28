---
id: w38-06-softmax-and-argmax
title: "Softmax, argmax and output probabilities"
week: 38
order: 6
minutes: 35
objectives:
  - compute softmax stably and state its properties (sums to 1, shift-invariant, not scale-invariant)
  - explain why training uses softmax with cross-entropy and prediction uses argmax
  - show that a two-class softmax is a sigmoid, and choose softmax or per-class sigmoids for a task
  - avoid the double-softmax bug with PyTorch's CrossEntropyLoss
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Activation Functions.pdf (sigmoid as a probability; softmax; raw outputs, the ArgMax layer and the SoftMax layer)"}
verified: false
---
# Softmax, argmax and output probabilities

The second half of the deck works through a small network with three output classes. Its raw outputs "have a broad range of values that is hard to interpret", so they go to "either an ArgMax layer or a SoftMax layer" before a prediction is made. That is the right question: what should the last layer do with raw scores?

The deck's example network has two inputs (0.5 and 0.37), two ReLU hidden units and three outputs. Its raw outputs are dog 1.43, cat −0.4 and rabbit 0.23. Recomputing them from the weights printed on the slides does not give these values, so treat the three scores as given. The deck's softmax of them is 0.69, 0.10 and 0.21. The exact values are 0.684, 0.110 and 0.206, so two of the deck's numbers are rounded the wrong way. The deck's point stands: softmax keeps the order of the scores, and its outputs add up to 1.

## Logits

The raw outputs of the last linear layer are called **logits**. For three classes (say cat, dog, rabbit) they might be [2.0, 1.0, 0.1]. They can be any real numbers. Only their differences carry meaning.

## Argmax: a decision, not a layer to train

**Argmax** returns the index of the largest logit: here, cat. Written as a vector, it puts 1 at the winner and 0 elsewhere. That is how a trained classifier makes its final prediction.

In the deck's example, argmax sets dog to 1 and "the final output values of Cat and Rabbit to 0". The deck then names the catch correctly: "we cannot use it to optimize the weights and biases", which is done by backpropagation. Here is why. Its output does not change at all when a logit changes slightly (unless two logits tie), so its derivative is zero almost everywhere. Backpropagation through argmax delivers no gradient. Training needs a smooth function of the logits.

## Softmax

**Softmax** turns logits z into probabilities:

```text
softmax(z)_i = e^(z_i) / Σ_j e^(z_j)
```

For [2.0, 1.0, 0.1] it gives about [0.659, 0.242, 0.099]. Three properties matter:

- **Each output is in (0, 1) and they sum to 1.** The deck says each output is between 0 and 1; summing to 1 is the property that makes them a distribution over the classes.
- **Shift-invariant.** Adding the same constant to every logit changes nothing, because e^c cancels from top and bottom.
- **Not scale-invariant.** Doubling the logits to [4.0, 2.0, 0.2] sharpens the result to about [0.864, 0.117, 0.019]. Dividing logits by a **temperature** T > 1 flattens it; language models use exactly this to control randomness.

The deck says "softmax decides for the class with the highest probability". Softmax decides nothing: it keeps every class's probability. Argmax of the softmax output picks the class, and it picks the same class as argmax of the logits, because softmax preserves order.

## Computing it safely

e^1000 overflows a 64-bit float. A naive softmax of [1000, 999] returns NaN. Shift-invariance gives the fix: subtract the largest logit first. Then the largest exponent is e^0 = 1, nothing overflows, and the result is unchanged: about [0.731, 0.269]. Every library does this internally.

## Training: softmax with cross-entropy

For a training example whose true class is k, the **cross-entropy** loss is −log p_k, where p = softmax(z): the negative log of the probability the model gave the right answer (week 11 met the two-class version as log loss). Its gradient with respect to the logits is remarkably simple:

```text
∂loss/∂z = p − y
```

where y is the one-hot vector of the true class. For our example with true class dog: p − y = [0.659, −0.758, 0.099]. The gradient pushes the dog logit up and the others down, each in proportion to how wrong it is. The exercise checks this formula numerically.

In PyTorch, `nn.CrossEntropyLoss` takes the **logits** and applies the (log-)softmax itself. A common bug is to add `nn.Softmax` as the model's last layer and then use CrossEntropyLoss: softmax is applied twice, the gradients shrink, and training slows badly. Apply softmax only when you need probabilities for display or decisions.

## Sigmoid or softmax?

The deck says sigmoid "outputs a probability" and is used for binary classification. Two refinements:

- **A two-class softmax is a sigmoid.** With logits [z, 0], softmax's first output is e^z / (e^z + 1) = σ(z). So one sigmoid output and a two-way softmax are the same model.
- **Multi-label is different from multi-class.** If an image can be both "cat" and "outdoors", the classes are not exclusive. Use one sigmoid per label, each trained with binary cross-entropy. Softmax forces the labels to compete for one unit of probability, which is right only when exactly one label is true.

Finally, an output between 0 and 1 is not automatically a trustworthy probability. Whether "0.9" really means right 90% of the time is a property called **calibration**, and it has to be measured on held-out data. Large networks are often overconfident.

## Summary

- Logits are raw scores; argmax picks the prediction but has no useful gradient.
- Softmax gives a distribution: sums to 1, shift-invariant, sharpened by scaling.
- Subtract the max logit before exponentiating.
- Cross-entropy gradient with respect to logits is p − y. Feed logits, not softmax outputs, to CrossEntropyLoss.
- Two-class softmax = sigmoid. Exclusive classes: softmax; independent labels: sigmoids.
