---
id: w52-05-one-way-anova-worked
title: "Exercise 5 part 1: one-way ANOVA, and two bugs that cancel"
week: 52
order: 5
minutes: 40
objectives:
  - compute a one-way ANOVA F statistic from between-group and within-group sums of squares
  - pass the right arrays to scipy.stats.f_oneway and write the decision rule correctly
  - report an effect size (eta squared) and a post-hoc test (Tukey HSD) after a significant F
  - check the ANOVA assumptions and say when "method affects score" is a causal claim
sources:
  - {id: nu-ccdatscl, scope: "Drive Export notebooks/Exercise5.ipynb (Part 1: exam_scores.csv with 50 students in methods A, B, C; counts, means, standard deviations, strip and box plot, f_oneway on boolean masks with its saved output, the reversed decision rule and the written conclusion); Drive Export notebooks/Exercise_5.ipynb (the corrected version: groups by Method, F = 165.18, written interpretation)"}
verified: false
---
# Exercise 5 part 1: one-way ANOVA, and two bugs that cancel

## The question and the data

A teacher asks whether three teaching methods (A, B, C) give different mean exam scores. The saved output lists all 50 students, so every number here was recomputed [ran].

| Method | n | Mean | SD |
|---|---|---|---|
| A | 17 | 78.59 | 2.58 |
| B | 17 | 86.29 | 2.37 |
| C | 16 | 71.94 | 1.77 |

- H₀: the three population means are equal.
- H₁: at least one mean differs.

The groups barely overlap: every B score (82 to 90) is above every C score (69 to 75). We expect a huge F.

## How the F statistic works

ANOVA compares two estimates of spread:

```text
  between groups: how far each group mean is from the grand mean (weighted by n)
  within groups:  how far each score is from its own group mean

  SS_between = sum over groups of n_g * (mean_g - grand mean)^2      df = k - 1   = 2
  SS_within  = sum over scores of (x - mean_of_its_group)^2          df = N - k   = 47
  F = (SS_between / 2) / (SS_within / 47)
```

For these data, SS_between = 1705.1 and SS_within = 242.6, so F = (1705.1 / 2) / (242.6 / 47) = 165.18 [ran]. If H₀ is true, F is near 1. An F of 165 with (2, 47) degrees of freedom gives p = 5.5 × 10⁻²² [ran].

## The first version: two bugs that cancel

The first notebook calls:

```python
stats.f_oneway(df['Method'] == 'A', df['Method'] == 'B', df['Method'] == 'C')
```

Each argument is a column of 50 True/False values, not the scores. So the test compares the share of students in each method: 0.34, 0.34 and 0.32. The saved output is F = 0.029, p = 0.971 [ran], which says "no difference".

The next cell decides:

```python
if p_value > alpha:
    print("Significant difference found (Reject H0)")
```

The sign is reversed: a large p means fail to reject. With p = 0.971, the reversed rule prints "Reject H0". The written conclusion then says the means differ, which is the correct answer, reached through two wrong steps.

Two habits catch both bugs:

1. **Print what you test.** Print the group arrays, or their means, just before the test. Three columns of True and False would show the first bug at once.
2. **Write the decision rule once, in a function** (exercise e2 uses `p < alpha` → reject), and reuse it.

The corrected notebook builds the three groups with `df[df['Method'] == 'A']['Score']` and gets F = 165.18. Its interpretation is right. It prints `P-value: 0.0000`, though. A p-value is never exactly zero; report "p < 0.001".

The first notebook also ends its plot cell with `ax.plot([1, 2, 3])` on a new figure. That shows an unrelated line chart under the box plot. Delete leftover test lines before you hand in.

## After a significant F: how big, and which groups?

A significant F says only that some means differ. Two more numbers make the answer useful.

**Effect size.** Eta squared η² = SS_between / SS_total = 1705.1 / 1947.7 = 0.875 [ran]. The method explains 87.5% of the variance in scores. That is enormous; real classroom studies rarely exceed a few percent.

**Which pairs differ?** Tukey's HSD tests all pairs and keeps the family-wise error at 5%: `stats.tukey_hsd(a, b, c)`.

| Pair | Difference | 95% CI | p |
|---|---|---|---|
| B − A | 7.71 | 5.82 to 9.59 | <0.001 |
| A − C | 6.65 | 4.74 to 8.57 | <0.001 |
| B − C | 14.36 | 12.44 to 16.27 | <0.001 |

All three pairs differ [ran]. Running three separate t-tests at α = 0.05 would raise the chance of at least one false positive; Tukey corrects for that.

## The assumptions

One-way ANOVA assumes independent observations, roughly normal scores within each group, and equal variances.

- Levene's test for equal variances: p = 0.35 [ran]. No evidence against equal variances.
- Shapiro-Wilk per group: p = 0.91, 0.75, 0.52 [ran]. No evidence against normality. With n ≈ 17 per group, these tests have little power, so a box plot is just as important.
- If the variances clearly differed, a Welch-type test would be safer. SciPy's `stats.alexandergovern(a, b, c)` gives 81.1, p = 2.4 × 10⁻¹⁸ here [ran]: the same conclusion.

## Does the method cause the difference?

The question says "affect". ANOVA shows an association. It shows a causal effect only if students were **randomly** assigned to methods. The file lists students 1 to 17 as A, 18 to 34 as B, 35 to 50 as C. That looks like three intact classes. Then the teacher, the class time or the students' prior level could explain the gap. The write-up should say how students were assigned.

## Summary

- F = between-group mean square / within-group mean square; here F(2, 47) = 165.18, p ≈ 5.5 × 10⁻²².
- Pass the score arrays, not boolean masks, to `f_oneway`. Reject H₀ when p < α.
- Report η² (0.875 here) and a post-hoc test such as Tukey's HSD.
- Check equal variances and normality; use a Welch-type test if variances differ.
- "Affect" needs random assignment; intact classes give an association only.
