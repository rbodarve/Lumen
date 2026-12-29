---
id: w53-02-the-paper-draft-to-final
title: "The final-project paper: from draft to final, and what a reviewer checks"
week: 53
order: 2
minutes: 45
objectives:
  - list what changed between the draft and the final paper, and why each change helps
  - cross-check reported statistics against each other (d to point-biserial r, U to rank-biserial r)
  - find places where the abstract, methods and results disagree, or where the methods disagree with the code
  - recompute a coefficient of variation and judge whether one tiny group drives it
sources:
  - {id: nu-ccdatscl, scope: "Final Project (Dota 2 Performance)/Paper/Paper_Dota2Performance_Draft.pdf (abstract, objectives, related work, methodology: participants, data collection, tools, operational definitions, cleaning, statistical analysis; results Tables II-V; discussion, limitations, conclusion, references); Final Project (Dota 2 Performance)/Paper/Paper_Dota2Performance_Final.pdf (research questions and hypotheses, Mann-Whitney U with rank-biserial r, Spearman correlations, CV from weekly averages, results by research question)"}
verified: false
---
# The final-project paper: from draft to final, and what a reviewer checks

## The paper in one paragraph

The paper follows one Dota 2 player's 99 matches from 16 November 2025 to 6 February 2026, in the IEEE conference format. Wins have a higher KDA (4.58 vs 2.05), GPM (539.67 vs 455.98) and XPM (769.94 vs 654.56) than losses. All three differences are significant. The paper concludes that combat efficiency, measured by KDA, separates wins from losses most clearly. Weekly KDA also varies more than gold and experience.

## What the final version improved

| Draft | Final | Why it helps |
|---|---|---|
| four objectives | four research questions, each with H₀ and H₁ | every result now answers a stated question |
| Welch t-tests and Pearson r | Mann-Whitney U with rank-biserial r, Spearman ρ | KDA is right-skewed (mean 3.35, median 2.67), so rank-based tests fit better |
| "Assists = times the player helped killing an enemy" | "number of enemy kills in which the player contributed" | a definition someone else can apply |
| KDA formula only | KDA with the rule "0 deaths counts as 1" | readers can reproduce the numbers |
| CV "across matches" | CV "using weekly averages" | the label now matches the computation (see below) |
| results in one block | results grouped by research question | easier to check each claim |

These are the changes a good reviewer asks for. The structure of the final paper (question → hypothesis → test → effect size → answer) is the model to copy.

## Checking numbers against each other

A reviewer cannot rerun the analysis, but can check whether the reported numbers fit together.

**Cohen's d and point-biserial r.** With group sizes n₁ = 51 and n₂ = 48, a d converts to a point-biserial correlation:

```text
  r = d / sqrt(d^2 + (N^2 - 2N) / (n1 * n2))        N = n1 + n2 = 99
```

The draft's d values 1.351, 0.577 and 0.537 give r = 0.564, 0.280 and 0.262 [ran]. These are exactly the "correlations with win outcome" in the abstract. So the abstract's correlations are the t-test results again, not new evidence.

**U and rank-biserial r.** For Mann-Whitney U, rank-biserial r = 2U / (n₁n₂) − 1. The final paper's U values 2153.5, 1627 and 1597 give 0.759, 0.329 and 0.305 [ran], matching its Table IV.

The numbers are internally consistent. That is worth knowing before raising other issues.

## Where the parts disagree

1. **The abstract was not updated.** The final paper's methods and results use Mann-Whitney and Spearman. Its abstract still reports t-tests and Pearson r = 0.564. A reader of the abstract alone gets the old analysis. The conclusion has the same leftover in a worse form: it calls 0.564, 0.280 and 0.262 Spearman ρ values. The results section gives the real Spearman values, ρ = 0.66, 0.29 and 0.26, and these follow from the paper's own U values (0.657, 0.285 and 0.264 [ran]). So the conclusion reports the old Pearson numbers under a new label. Rewrite the abstract and the conclusion last, from the final results.
2. **"One week" remains.** Objective 1 in the draft and the related-work paragraph in both versions speak of "a week of match data". The data cover 12 weeks.
3. **The participant.** Both versions say the participant "provided informed consent" and was anonymised. The retrieval code (lesson 01) selected the first stranger from public matches who met a playtime rule, and printed the profile. The methods must describe what the code did. If consent was obtained after selection, say how. If not, remove the claim and describe the data as public match records with the player anonymised in all materials.
4. **The limitations assume a student.** "Academic workload, stress and fatigue" fits a known participant, not an anonymous player chosen by a script.
5. **Cross-references point to the wrong table.** The text says "Table I presents overall descriptive statistics", but the statistics are in Table II; Table I lists the collected variables. LaTeX's `\label` and `\ref` (or Word's cross-reference fields) keep numbers right when tables move.

## Is the CV result driven by one match?

Table V reports SD and CV for KDA, GPM and XPM. They reproduce exactly from the 13 calendar-week means [ran]: KDA 42.73%, GPM 23.55%, XPM 19.75%. Two problems:

- One of the 13 weeks holds **a single match** (lesson 01), with a GPM of 834. A one-match "average" is as noisy as a match. Without that week, the GPM CV drops from 23.55% to 17.16% and the XPM CV from 19.75% to 14.77% [ran].
- Weekly means hide match-to-match variation. The match-level CVs are KDA 67.0%, GPM 30.1%, XPM 31.0% [ran].

The conclusion "KDA varies more than GPM and XPM" survives all three versions. Say so in the paper: a robustness check makes a claim stronger.

## Language: association, not cause

The final deck calls KDA "the primary driver of match outcomes". The paper says KDA is "the strongest contributor to match success". Week 52 lesson 03 showed why the data cannot carry that: the winning side gets more kills and fewer deaths because it is winning. Use "KDA differs most between wins and losses" or "KDA is most strongly associated with the result".

The practical advice, "improving combat efficiency may enhance match performance", is a causal claim too. Mark it as a hypothesis for future work.

## References

- Reference [3] prints the journal as `*Intelligence* (Special Issue on Games)`, with the asterisks visible. They are leftover Markdown. The URL path also begins with the ISSN 2504-2289, so check that the journal named matches the journal at that address. Copy the citation from the article page.
- Reference [4] is a blog post. It can support "teams use analytics", but a peer-reviewed source is stronger.
- The paper compares its results with "prior gaming analytics studies" without citing them. Every comparison needs a reference.

## Summary

- The final version added research questions, hypotheses, rank-based tests with effect sizes, and clearer definitions.
- Cross-check: d → point-biserial r and U → rank-biserial r both reproduce the reported values.
- Update the abstract last; remove "one week"; make the participant section match the code.
- The CV ranking holds with and without the one-match week and at match level; report that check.
- Write "associated with", not "drives"; use automatic cross-references, and copy citations from the source.
