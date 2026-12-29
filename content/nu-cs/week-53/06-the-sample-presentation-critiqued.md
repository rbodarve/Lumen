---
id: w53-06-the-sample-presentation-critiqued
title: "The sample presentation: what to copy, and correlations that are not findings"
week: 53
order: 6
minutes: 40
objectives:
  - name the strengths of the course's sample final presentation that are worth copying
  - recognise correlations that hold by definition (profit and margin, waste rate and unsold servings)
  - control the error rate when a heatmap tests many correlations at once
  - check whether a pooled correlation is really a difference between groups
sources:
  - {id: nu-ccdatscl, scope: "Week 14/Sample_Presentation_EateryFoodWaste_Baldeo.pdf (29 slides: title, abstract, objectives, data collection over 30 days, processing, analysis techniques, chart slides for profit and waste, correlation summary, heatmap, profit-versus-waste scatter with Pearson r = -0.34, one-way ANOVA F = 57.27, synthesis, conclusions; slides 15, 18 and 20 viewed as images)"}
verified: false
---
# The sample presentation: what to copy, and correlations that are not findings

## The project

The course's sample final presentation (week 14) studies a small Filipino eatery with a rotating menu. For 30 days the owner recorded, per dish and day, the cost, the price, the servings prepared, sold and left unsold. From these come revenue, profit and waste rate. The deck has 29 slides and reports two tests: a one-way ANOVA of profit across dish categories (F = 57.27, p < 0.001) and Pearson correlations.

The study has a real business question, data collected for it, and a clear recommendation. The author's name is on the deck; this lesson refers to it only as "the sample".

## What to copy

- **A one-paragraph abstract on slide 3.** Question, data, methods, findings and implication in five sentences. The audience knows the story before the charts.
- **Objectives that map to tests.** "Determine whether mean profit differs significantly among dish categories" leads straight to the ANOVA slide.
- **A results slide that states the decision.** "F = 57.27, p < 0.001. Reject H₀ → mean profits significantly differ across categories", followed by a ranking: fish highest, then vegetable and soup, pork, and chicken lowest. The ranking slide leaves out beef, which slide 14 puts third (mean profit: fish 365, vegetable 251, beef 240, soup 110, pork 63, chicken −22). Check a summary slide against its own chart.
- **A synthesis slide** that turns results into actions: prioritise fish and vegetable dishes, control chicken, keep soup.
- **Charts sorted by value with labels on the bars.** Slide 15 ranks mean waste rate by dish type, from chicken (0.149, about 15%) to soup (0).

Compared with the Dota 2 deck (lesson 03), the sample is shorter per slide and closer to "one message per slide".

## Correlations that hold by definition

Slide 18 lists the "strongest profit drivers":

| Pair | r | Why it is not a finding |
|---|---|---|
| profit and profit margin | 0.947 | margin = profit / revenue; profit is in both |
| profit and cost ratio | −0.947 | if cost ratio = cost / revenue, it equals 1 − margin, so it mirrors the line above exactly |
| waste rate and unsold | 0.995 | waste rate = unsold / prepared, and prepared varies only from 10 to 15 |
| servings and units sold | 0.800 | you cannot sell more than you prepare |

These numbers are arithmetic, not discoveries. The two 0.947 values being equal and opposite is the giveaway: one column is a linear function of the other. Before reporting a correlation, ask "is one variable computed from the other?" If yes, leave the pair out, or present it as a check that the computation worked.

The real findings on that slide are the ones between separately measured quantities, such as profit and units sold (0.561).

## Many correlations, one decision

The heatmap slide says: "Multiple significant correlations → Reject H₀." A heatmap of k variables holds k(k − 1)/2 tests. Ten variables give 45 tests. At α = 0.05, about 2 of 45 would come out "significant" by chance even if no correlation existed.

There is no single H₀ for a heatmap. State one hypothesis per pair you care about, chosen before looking. If you test many, adjust the p-values. The Holm method is simple and valid:

```text
  sort the m p-values from smallest to largest: p(1) <= p(2) <= ...
  compare p(i) with alpha / (m - i + 1), starting at i = 1
  reject while p(i) is below its threshold; stop at the first one that is not
```

The slides give no p-values for the correlations at all, so the audience cannot check any "significant". Put r, p and n next to each correlation you claim.

A small wording point: the slides write H₁ as "significant linear correlation (r ≠ 0)". Hypotheses are about the population correlation ρ, and "significant" describes a test result, not a hypothesis. Write H₀: ρ = 0, H₁: ρ ≠ 0.

## Is the waste-profit link a difference between dishes?

The abstract says a "moderate negative correlation between waste rate and profit confirms that overproduction reduces earnings". Slide 20 shows the scatter: waste rate against profit, coloured by dish type, with r = −0.34.

The colours tell a second story. The chicken points sit together at high waste (about 0.15 to 0.22) and low or negative profit. Fish points stay high in profit across waste rates from 0 to about 0.15. Much of the overall negative slope may come from the gap **between** chicken and the other dishes, not from waste lowering profit **within** a dish.

Two checks separate the two stories:

1. **Correlation within each dish type.** If the within-group correlations are near zero while the pooled r is −0.34, the pooled r is a category effect.
2. **A model with both terms:** profit ~ waste rate + dish type. The waste coefficient then measures the within-dish relation.

Even within a dish, "overproduction reduces earnings" is causal. Unsold servings are a cost by definition, so some negative relation is built in; a slow day lowers sales and raises waste at once. The fair claim is "high-waste days and dishes earned less". Profit and waste for the same dish on different days are also not independent observations, which the ANOVA and the correlations assume.

The waste rates on the scatter fall in a few columns (0, about 0.07, about 0.14, about 0.2). With 10 to 15 servings prepared, one unsold serving out of 15 is 0.067, two is 0.133. A variable with so few values is closer to a count than to a continuous measure; a rank correlation, or a model of unsold servings as counts, fits it better.

## Template leftovers

Every slide carries the template's "Studio Shodwe", "Home", "Profile" and "Our Contact" labels. They are website buttons from a design template and mean nothing in a talk. Remove template placeholders before presenting.

## Summary

- Copy the abstract slide, objectives that map to tests, a decision slide with F and p, and a synthesis of actions.
- Drop correlations that hold by construction (profit with margin, waste rate with unsold).
- A heatmap is many tests: one hypothesis per pair, p-values shown, and a correction such as Holm.
- Check pooled correlations within groups; the waste-profit link may be mostly chicken versus the rest.
- Write H₀: ρ = 0, and delete template placeholders.
