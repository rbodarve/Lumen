---
id: w12-01-odds-and-probability
title: "Odds and probability: the lotto, log-odds and the logit"
week: 12
order: 1
minutes: 35
objectives:
  - convert between probability, odds and log-odds in both directions
  - distinguish "1 in N" (a probability) from "1 to N" (odds)
  - explain why log-odds make "in favour" and "against" symmetric
  - recognise the logit as the link that makes logistic regression linear
sources:
  - {id: nu-ccmaclrl, scope: "5 - Logistic Regression/Odds and Probability.pdf (Grand Lotto 6/55, odds vs probability, log odds, logit function, summary)"}
verified: false
---
# Odds and probability: the lotto, log-odds and the logit

Week 11 used the log-odds form of logistic regression, `ln(p / (1 − p)) = b + w·x`, without dwelling on it. The course's odds
slides explain the idea from scratch, starting with a lottery ticket. This lesson follows them and fixes two small slips along the
way.

## The lotto example

Grand Lotto 6/55: pick 6 different numbers from 1 to 55, order does not matter. The number of possible tickets is the binomial
coefficient

```
C(55, 6) = 55! / (6! · 49!) = 28 989 675
```

So one ticket wins the jackpot with probability 1 / 28 989 675 ≈ 3.45 × 10⁻⁸, or 0.00000345%. The slides' other figures check
out too:

- 1% of all combinations is 289 897 tickets (the slides round down to 289 896).
- Buying every combination costs ₱695 752 200, which is ₱24 per ticket.
- After the 1% agent commission and 20% tax, you keep 0.99 × 0.8 = 79.2% of a prize. Breaking even needs a jackpot of
  695 752 200 / 0.792 = ₱878 475 000, the slides' figure.

`math.comb(55, 6)` computes the count in Python.

## Probability is not odds

The slides then switch to a simpler case: "the odds in favour of me winning are 1 to 4". Picture five games: one win, four losses.

- **Odds** compare *happening* with *not happening*: 1 win to 4 losses, odds = 1/4 = **0.25**.
- **Probability** compares *happening* with *everything*: 1 win in 5 games, p = 1/5 = **0.2**.

The conversions:

```
odds = p / (1 − p)          p = odds / (1 + odds)
```

Check: 0.2 / 0.8 = 0.25, and 0.25 / 1.25 = 0.2.

This exposes a slip in the lotto slide. It says the odds of winning are "1:28,989,675". With one winning ticket and 28 989 674
losing ones, the **odds** are 1 to 28 989 674. "1 **in** 28 989 675" is the **probability**. For rare events the two are almost
equal, which is why everyday speech mixes them up. For common events they differ a lot: p = 0.5 is odds of 1.

## The asymmetry of odds

The slides tabulate odds as the record changes:

| Wins : losses | Odds | Probability |
|---|---|---|
| 1 : 16 | 0.062 | 0.059 |
| 1 : 8 | 0.125 | 0.111 |
| 1 : 4 | 0.25 | 0.2 |
| 4 : 3 | 1.33 | 0.571 |
| 8 : 3 | 2.67 | 0.727 |
| 16 : 3 | 5.33 | 0.842 |

Odds *against* you squeeze into the interval (0, 1). Odds *in favour* spread over (1, ∞). So "1 to 6 against" is 0.17, while "6 to
1 in favour" is 6. The two situations are mirror images, but their numbers look nothing alike.

## Log-odds fix it

Take the natural log:

```
ln(1/6) = −1.79        ln(6/1) = +1.79
```

Now the two cases sit at equal distances on either side of 0. Even odds (1 to 1) map to ln 1 = 0. Log-odds range over the whole
real line, from −∞ to +∞. (The slide says the log makes everything "asymmetrical"; its own summary correctly says "symmetrical".)

## The logit

The log of the odds, as a function of the probability, is the **logit**:

```
logit(p) = ln( p / (1 − p) )
```

It maps (0, 1) onto (−∞, +∞). Its inverse is the sigmoid from week 11: `p = σ(z) = 1 / (1 + e^(−z))`.

This is the slides' closing point and the reason logistic regression works. A straight line `b + w·x` can take any real value, so it
cannot model a probability directly. It *can* model log-odds. Logistic regression says: **the log-odds are linear in x**. Then the
sigmoid turns them back into a probability.

## Reading a coefficient with odds

If the log-odds rise by w for each unit of x, the odds are **multiplied** by e^w. That factor is the **odds ratio**. With w = 0.693,
each unit doubles the odds (e^0.693 ≈ 2). Lesson 3 reads Titanic coefficients this way.
