---
id: w39-05-the-keras-quickstart-in-pytorch-terms
title: "The Keras quickstart, read in PyTorch terms"
week: 39
order: 5
minutes: 35
objectives:
  - "explain each step of the TensorFlow quickstart: load, scale, build, compile, fit, evaluate"
  - predict the untrained model's loss (about ln 10) and its parameter count
  - map the Keras model to an equivalent PyTorch model and training loop
  - correct the deck's description of TensorFlow and of test-set evaluation
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/Introduction to TensorFlow.pdf (what TensorFlow and tensors are; the eight steps of building a model)"}
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/python_implementation/1 - tensorflow_quickstart_for_beginners.ipynb (MNIST, Sequential, Dense, Dropout, logits, SparseCategoricalCrossentropy, compile, fit, evaluate, probability model)"}
verified: false
---
# The Keras quickstart, read in PyTorch terms

The course's first notebook is TensorFlow's official quickstart: classify MNIST handwritten digits with a small network in about ten lines of Keras. This curriculum's examples use PyTorch, the more common choice in 2026 research and in much of industry. The ideas are identical; only the spelling differs. This lesson reads the notebook line by line and gives the PyTorch version next to it.

## The deck's description of TensorFlow

The TensorFlow deck says TensorFlow was released by Google Brain in 2015, which is right, and that it "is based on Python programming language and performs numerical computations using data flow graphs". Two corrections. TensorFlow's core is written in C++ (with GPU kernels in CUDA); Python is its main **interface**. And since TensorFlow 2.0, code runs **eagerly** by default, line by line like NumPy; graphs are built only when you ask for them with `tf.function`. The deck's "a tensor is a multi-dimensional array" is right, and the same holds for PyTorch tensors.

## The notebook, step by step

1. **Load**: `mnist.load_data()` gives 60,000 training and 10,000 test images of 28×28 pixels, with labels 0–9.
2. **Scale**: dividing by 255.0 maps pixel values from 0–255 to 0–1. Inputs of a sensible size keep the first layer's pre-activations in a range where training behaves well.
3. **Build**: `Sequential([Flatten(input_shape=(28, 28)), Dense(128, activation='relu'), Dropout(0.2), Dense(10)])`.
   - Flatten turns each image into 784 numbers.
   - Dense(128) is a fully connected layer with ReLU.
   - **Dropout(0.2)** randomly zeroes 20% of the hidden outputs during training only, a regulariser that discourages units from relying on each other.
   - Dense(10) has no activation: it outputs **logits**, one per digit.
4. **Loss**: `SparseCategoricalCrossentropy(from_logits=True)`. "Sparse" means labels are integers (7), not one-hot vectors. `from_logits=True` says the model outputs logits, so the loss applies softmax itself, which is the stable arrangement from week 38.
5. **Compile**: chooses the optimiser (Adam), the loss and the metric (accuracy).
6. **Fit**: five epochs, each one pass over the 60,000 training images in mini-batches (32 by default).
7. **Evaluate**: loss and accuracy on the test images; the notebook reports about 98%.
8. **Probabilities**: wrapping the model with a Softmax layer gives probabilities for display.

## Two numbers to predict before running

**Parameters.** From lesson 01: 784·128 + 128 = 100,480 and 128·10 + 10 = 1,290, so 101,770. Flatten and Dropout have none. `model.summary()` prints this; checking it against your own count catches shape mistakes.

**Initial loss.** An untrained model outputs nearly equal probabilities, about 1/10 per class. The cross-entropy is then −ln(1/10) = ln 10 ≈ 2.30, as the notebook says. If your first loss is far from ln K for K classes, something is wrong before training even starts: the labels, the loss, or the scaling.

## Evaluate on what?

The notebook evaluates on the test set. Its comment says evaluation is done "usually on a validation set or test set", as if the two were interchangeable. They are not. If you look at test accuracy, change the model, and look again, the test set has become part of model selection and no longer estimates performance on new data. The usual practice: hold out part of the training data as a validation set for all decisions (Keras: `validation_split=0.1` in `fit`), and touch the test set once at the end.

## The same model in PyTorch

```python
import torch
from torch import nn

model = nn.Sequential(
    nn.Flatten(),             # (N, 28, 28) -> (N, 784)
    nn.Linear(784, 128), nn.ReLU(),
    nn.Dropout(0.2),
    nn.Linear(128, 10),       # logits
)
loss_fn = nn.CrossEntropyLoss()          # takes logits and integer labels
opt = torch.optim.Adam(model.parameters())

def train_step(x, y):                    # x: float (N, 28, 28), y: int64 (N,)
    model.train()                        # dropout on
    opt.zero_grad()
    loss = loss_fn(model(x), y)
    loss.backward()                      # backpropagation (lesson 04)
    opt.step()
    return loss.item()

x = torch.rand(32, 28, 28)
y = torch.randint(0, 10, (32,))
print(sum(p.numel() for p in model.parameters()))   # 101770
print(round(train_step(x, y), 1))                    # close to ln 10 ≈ 2.3
```

What Keras hides in `compile` and `fit`, PyTorch writes out: zero the gradients, forward, loss, backward, step. `model.train()` and `model.eval()` switch dropout on and off; Keras does this automatically in `fit` and `evaluate`. Forgetting `model.eval()` before testing in PyTorch is a classic bug: dropout keeps zeroing units and the accuracy looks worse than it is.

## Summary

- Scale inputs, output logits, and let the loss apply softmax (`from_logits=True`, `CrossEntropyLoss`).
- Predict the parameter count and the initial loss ln K before training.
- Choose models on a validation set; use the test set once.
- Keras `compile`/`fit` = PyTorch's zero_grad, forward, loss, backward, step; mind train/eval mode.
