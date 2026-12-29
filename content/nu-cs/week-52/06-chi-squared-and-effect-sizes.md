---
id: w52-06-chi-squared-and-effect-sizes
title: "Exercise 5 part 2: the chi-squared test, Yates' correction and effect sizes"
week: 52
order: 6
minutes: 40
objectives:
  - compute expected counts and the chi-squared statistic of a contingency table by hand
  - explain why scipy's 2x2 result differs from the hand result (Yates' continuity correction)
  - avoid passing a table with margins to chi2_contingency
  - report an effect size (rates, odds ratio, Cramér's V) and read "fail to reject" correctly
sources:
  - {id: nu-ccdatscl, scope: "Drive Export notebooks/Exercise5.ipynb (Part 2: litteringdata.csv with 40 people; value counts; crosstab with margins; hypotheses; chi2_contingency on the table without margins; the decision cell that reads the ANOVA p-value; conclusion); Drive Export notebooks/Exercise_5.ipynb (crosstab Litter x Gender without margins, chi-squared 2.525, p 0.112, dof 1, expected counts); Final Project (Dota 2 Performance)/Code/Datasci_Analysis.ipynb (an earlier copy of the analysis notebook: t-tests without Cohen's d and without the kills-per-minute table)"}
verified: false
---
# Exercise 5 part 2: the chi-squared test, Yates' correction and effect sizes

## The question and the table

A survey of 40 people asks: "Is gender associated with littering?" Each row is one person with Gender (Male/Female) and Litter (Yes/No). The saved crosstab:

| | No | Yes | Total |
|---|---|---|---|
| Female | 14 | 6 | 20 |
| Male | 8 | 12 | 20 |
| Total | 22 | 18 | 40 |

30% of the women and 60% of the men littered.

- H₀: gender and littering are independent.
- H₁: they are associated.

## Expected counts and the statistic by hand

Under independence, each cell's expected count is (row total × column total) / grand total.

```text
  expected Female-No = 20 * 22 / 40 = 11      expected Female-Yes = 20 * 18 / 40 = 9
  expected Male-No   = 20 * 22 / 40 = 11      expected Male-Yes   = 20 * 18 / 40 = 9

  chi2 = sum over cells of (observed - expected)^2 / expected
       = 9/11 + 9/9 + 9/11 + 9/9 = 3.636           df = (2 - 1)(2 - 1) = 1
```

Every cell is 3 away from its expected count. χ² = 3.636 gives p = 0.0565 [ran].

## Why scipy says 2.525

Both notebooks report χ² = 2.525 and p = 0.112, not 3.636. For a 2×2 table, `chi2_contingency` applies **Yates' continuity correction** by default. It shrinks each |observed − expected| by 0.5 before squaring. Each gap of 3 becomes 2.5, so χ² = 6.25/11 + 6.25/9 + 6.25/11 + 6.25/9 = 2.525 [ran].

The correction makes the test more conservative for small samples. It is often too conservative. The exact alternative for a 2×2 table is Fisher's exact test: `stats.fisher_exact(table)` gives p = 0.111 [ran]. Here all three p-values are above 0.05, but p = 0.057 versus 0.112 shows how much the choice matters near the line. Say which version you report: `chi2_contingency(table, correction=False)` gives the uncorrected one.

The rule of thumb for the chi-squared approximation is an expected count of at least 5 in every cell. Here the smallest is 9, so it holds.

## The margins trap

`pd.crosstab(..., margins=True)` adds an "All" row and column. The first notebook passes `contingency_table.iloc[:-1, :-1]` to the test, which removes them: correct. If the totals stay in, scipy treats "All" as a third gender and a third answer. It reports df = 4 and p = 0.457 [ran], a meaningless result. Build the table for the test without margins, and print the margins separately for the reader.

The corrected notebook puts Litter in the rows and Gender in the columns. Transposing a table does not change χ², df or p.

## The p-value from the wrong test

The first notebook's decision cell reads:

```python
if p_value < alpha:
```

`p_value` is the variable from the ANOVA in part 1 (0.971). The chi-squared result is stored in `p`. The cell prints "fail to reject", which happens to match p = 0.112, so the bug is invisible. A notebook that reuses names across sections invites this. Use distinct names (`p_anova`, `p_chi2`), or wrap each test in a function that returns its own result.

## "Fail to reject" is not "no association"

Both notebooks word the result carefully: "no statistically significant evidence" of an association. That is right. The easy slip is to shorten it to "there is no association", which says too much. And neither notebook reports how large the gap is. The data show 30% versus 60%: men littered twice as often in this sample. The test says only that 40 people are too few to rule out chance as the reason.

Report the size of the association with the test:

- **The two rates:** 30% and 60%, a difference of 30 percentage points.
- **The odds ratio:** (12 × 14) / (8 × 6) = 3.5 [ran]. The odds of littering are 3.5 times higher for the men in this sample.
- **Cramér's V** (φ for a 2×2 table): √(χ² / n) = √(3.636 / 40) = 0.30 [ran], a medium association by common rules of thumb.

A careful conclusion: "Men littered more often (60% vs 30%, OR 3.5), but with 40 people the difference is not statistically significant (Yates χ²(1) = 2.53, p = 0.11; Fisher p = 0.11). A larger sample is needed." The survey also needs a note on how people were chosen and how littering was observed.

## The same lesson in the final project

The final-project folder holds an earlier copy of the Dota 2 analysis notebook (lesson 03). It runs the same Welch t-tests but prints only t and p. The later copy adds Cohen's d and a kills-per-minute table. That change is the theme of this lesson: a p-value says whether a difference is distinguishable from chance; an effect size says how large it is. A report needs both.

## Summary

- Expected count = row total × column total / grand total; χ² sums (O − E)² / E; df = (r − 1)(c − 1).
- For 2×2 tables scipy applies Yates' correction by default (here 2.525 instead of 3.636). Say which you report, or use Fisher's exact test.
- Never pass margins to `chi2_contingency`.
- Give each test's p-value its own name.
- "Fail to reject" with n = 40 is not "no association": report rates, the odds ratio and Cramér's V.
