---
id: w39-06-celsius-fit-and-saving-models
title: "The Celsius model, and saving what you trained"
week: 39
order: 6
minutes: 35
objectives:
  - solve the Celsius-to-Fahrenheit task by least squares and compare it with the notebook's 500 epochs of Adam
  - explain why plain gradient descent learns the bias slowly when inputs are not scaled
  - distinguish saving weights only from saving a whole model, and use checkpoints
  - load model files safely
sources:
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/python_implementation/3 - celsius_to_fahrenheit.ipynb (training data, Dense(units=1), MSE, Adam(0.1), 500 epochs, history)"}
  - {id: nu-ccdeplrl, scope: "1 - Introduction to Deep Learning/python_implementation/2 - save_and_load_a_model.ipynb (ModelCheckpoint, save_weights_only, .weights.h5, load_weights, whole-model saving)"}
verified: false
---
# The Celsius model, and saving what you trained

Two short notebooks finish the introduction. The first trains a one-neuron network to convert Celsius to Fahrenheit. The second shows how to save a trained model and load it again. Both are official tutorials and both are correct. This lesson asks the questions they skip: was a neural network needed, why did it take 500 epochs, and what exactly is in a saved file?

## The Celsius data

The notebook gives seven pairs: −40, −10, 0, 8, 15, 22 and 38 °C with −40, 14, 32, 46, 59, 72 and 100 °F. The true rule is F = 1.8·C + 32. Three targets are rounded: 8 °C is 46.4 °F, 22 °C is 71.6 °F, and 38 °C is 100.4 °F. So no line fits the data exactly, and the best the model can learn is slightly off 1.8 and 32.

The model is `Dense(units=1, input_shape=[1])`: one weight and one bias, so ŷ = w·C + b. That is linear regression. It has a closed-form least-squares solution, computed instantly:

```text
w = 1.7979,  b = 31.9525
```

The notebook trains for 500 epochs with Adam at learning rate 0.1 and reaches values close to these. Its summary says "We trained it with 3500 examples (7 pairs, over 500 epochs)". The parenthesis is the honest part: there are 7 examples, each seen 500 times. Repeating data is not the same as having more of it. The notebook concedes that a plain Python function would be simpler, but that would not be machine learning: the point is to watch a model find a rule from examples. As engineering, it is a reminder to try the simplest method first. A neural network earns its cost when no closed form exists.

## Why 500 epochs?

Try plain gradient descent instead of Adam, starting from w = b = 0 with learning rate 0.001. After 500 epochs it reaches w ≈ 1.90, b ≈ 19.7: the weight is close, but the bias is far from 32.

The reason is scale. The Celsius inputs range from −40 to 38, so the loss is very steep in w (its curvature is 2·mean(C²), about 1,120) and very flat in b (curvature 2). Lesson 03 showed that the learning rate must suit the steepest direction; here that makes steps in b tiny. Two standard fixes:

- **Scale the input**: standardise C to mean 0 and standard deviation 1. Both directions then have similar curvature, and plain gradient descent converges quickly.
- **Use an adaptive optimiser**: Adam scales each parameter's step by a running estimate of its own gradient size, so the flat direction gets larger steps. This is why the notebook's Adam run works without scaling.

## Saving: weights only, or the whole model

The second notebook trains a 784-512-10 network (407,050 parameters, by lesson 01's formula) on 1,000 MNIST images and saves it in several ways:

- **Weights only**: `ModelCheckpoint(..., save_weights_only=True)` writes a `.weights.h5` file at the end of each epoch. To use it, you must first rebuild the same architecture in code, then call `load_weights`. The file has numbers, not structure.
- **Whole model**: `model.save("my_model.keras")` stores the architecture, the weights and the optimiser state together; `keras.models.load_model` restores everything. Saving the optimiser state matters if you want to **resume** training exactly where it stopped.
- **Checkpoints**: a file name pattern such as `cp-{epoch:04d}.weights.h5` keeps one file per epoch, so you can go back to the best epoch rather than the last.

PyTorch's convention is the weights-only one: `torch.save(model.state_dict(), "model.pt")`, then build the model class and call `model.load_state_dict(torch.load("model.pt", weights_only=True))`. For resuming, save a dictionary with the model's and the optimiser's state dicts and the epoch number.

## Loading files safely

Some model formats can run code when loaded. Python's pickle, which older PyTorch files use, will execute whatever the file tells it to. A model file from an untrusted source is therefore as dangerous as a program from that source. Two habits help: load with `weights_only=True` in PyTorch, which refuses arbitrary objects, and prefer formats that store only tensors, such as safetensors, for files you share or download.

## Summary

- The Celsius task is linear regression; least squares gives w ≈ 1.798, b ≈ 31.95 at once.
- Unscaled inputs make the bias learn slowly under plain gradient descent; scale inputs or use Adam.
- Weights-only files need the architecture rebuilt in code; whole-model files carry it.
- Save the optimiser state to resume training; keep per-epoch checkpoints to pick the best.
- Treat model files from strangers as programs; load weights only.
