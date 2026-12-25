---
id: w05-04-what-is-ml
title: "What machine learning is: learning the rule from examples"
week: 5
order: 4
minutes: 35
objectives:
  - contrast traditional programming with machine learning
  - define feature, label, example, model, parameter, training, loss and inference
  - name the three main kinds of learning and the task each fits
  - explain why ML needs data that represents the cases it will meet
sources:
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/Introduction to Machine Learning.pdf (applications, what is ML, the ML paradigm)"}
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/MIT slides/Artificial Intelligence and Machine Learning.pdf (supervised, unsupervised and reinforcement learning; regression)"}
  - {id: nu-ccmaclrl, scope: "1 - Introduction to Machine Learning/MIT slides/Introduction to Machine Learning.pdf (6.0002 lecture 11: learning from examples)"}
verified: false
---
# What machine learning is: learning the rule from examples

Look at these pairs and guess the rule:

```
 input   0     8     15    22
 output  32    46.4  59    71.6
```

Each step of 1 in the input adds 1.8 to the output, starting from 32: output = 1.8 × input + 32, the Celsius-to-Fahrenheit rule.
You were not given the rule. You **inferred it from examples**. That is exactly what machine learning does.

## Two paradigms

```
 Traditional programming:   input + rule (you write it)  ──►  output
 Machine learning:          input + output (examples)    ──►  rule (the model learns it)
```

For conversion formulas, write the rule yourself. ML pays off when nobody can write the rule down: recognising a face,
translating Filipino to English, recommending a video, spotting a fraudulent payment. A translator written as `if word == "bahay":
return "house"` would need millions of branches and would still fail on grammar and context.

## The vocabulary

| Term | Meaning | In the Celsius example |
|---|---|---|
| **feature** (input, $x$) | a measured property that the model sees | the Celsius value |
| **label** (target, $y$) | the answer we want predicted | the Fahrenheit value |
| **example** | one (features, label) pair; a row of the table | (8, 46.4) |
| **model** | a function with adjustable numbers that maps $x$ to a prediction $\hat y$ | $\hat y = w x + b$ |
| **parameters** (weights) | the adjustable numbers, learned from data | $w$ and $b$ |
| **loss** | one number that measures how wrong the predictions are | mean squared error |
| **training** | adjusting the parameters to make the loss small | finding $w = 1.8$, $b = 32$ |
| **inference** | using the trained model on new inputs | predicting 100.4 for 38 °C |

A model is usually more general than this straight line. A neural network has millions of parameters, but the words keep the
same meaning.

## Three kinds of learning

| Kind | Data | Goal | Examples |
|---|---|---|---|
| **Supervised** | inputs **with** labels | predict the label of new inputs | spam or not, house price, iris species |
| **Unsupervised** | inputs **without** labels | find structure | customer segments (clustering), compression |
| **Reinforcement** | actions and rewards from an environment | learn a policy that maximises total reward | game players (AlphaGo), robot control |

Supervised learning splits by the type of label:

- **Regression**: a number (temperature, price).
- **Classification**: a category (species, spam or not).

Later subjects go deeper. Reinforcement Learning covers the third kind. Deep Learning and Data Science build on the first two.

## Learning from examples needs the right examples

The MIT lecture represents each animal as a **feature vector**: has-scales, cold-blooded, number of legs, and so on. It then
classifies a new animal by comparing it with known ones. Two lessons follow from it:

1. **The features decide what can be learned.** With only "number of legs", a snake and a fish look identical. Choosing and
   building features (*feature engineering*) is often more important than the choice of algorithm.
2. **The examples must represent the cases the model will meet.** A model trained on temperatures from 0-40 °C has seen nothing
   about -50 °C. A face recogniser trained mostly on one group of people works worse on others. A model learns only what its data
   contains, including its biases.

## Summary

- Traditional programming: input + rule → output. ML: input + output → rule.
- Use ML when the rule cannot be written by hand but examples are available.
- Feature → model (with parameters) → prediction. The loss measures error; training lowers it; inference applies the model.
- Supervised (regression or classification), unsupervised, reinforcement.
- Features and representative data limit what any model can learn.
