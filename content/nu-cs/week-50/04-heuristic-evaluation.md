---
id: w50-04-heuristic-evaluation
title: "Heuristic evaluation: ten heuristics, eight golden rules and how to run a review"
week: 50
order: 4
minutes: 30
objectives:
  - name Nielsen's ten usability heuristics and Shneiderman's eight golden rules, and match a problem to a heuristic
  - run a heuristic evaluation with 3–5 evaluators, two walkthroughs and a debrief
  - combine evaluators' severity ratings into a ranked problem list
  - prevent input errors with format checks such as the Luhn check digit
sources:
  - {id: nu-ccinthci, scope: "Week 10/Reference_CCINTHCI_HeuristicDesign.pdf (ten heuristics with the credit-card example under error prevention; UI vs UX; pros and cons of heuristic evaluation; eight steps to conduct one; eight golden rules of interface design; risk, stress and attention in representation)"}
verified: false
---
# Heuristic evaluation: ten heuristics, eight golden rules and how to run a review

A heuristic evaluation (HE) is an expert review. A few evaluators walk through an interface and check it against a short list of usability principles, called heuristics. Lesson 2 placed "ongoing heuristic evaluations" in UCD's implementation phase. The course reference gives the two standard lists and the procedure. This lesson adds the two steps that turn a review into a decision: rating severity and ranking the problems.

## The ten heuristics

The reference lists ten "heuristic commandments" without naming their source. They are Jakob Nielsen's ten usability heuristics (1994).

| # | heuristic | violation example |
|---|---|---|
| 1 | visibility of system status | a Save button that gives no sign it worked |
| 2 | match between system and the real world | "kWh consumption delta" instead of "used this month" |
| 3 | user control and freedom | no back or cancel in a multi-step form |
| 4 | consistency and standards | "Delete" on one screen and "Remove" on the next for the same action |
| 5 | error prevention | a free-text date field that accepts "31/02" |
| 6 | recognition rather than recall | asking the user to type an appliance model instead of offering a list |
| 7 | flexibility and efficiency of use | no shortcut or saved preset for frequent users |
| 8 | aesthetic and minimalist design | a home screen crowded with promotions |
| 9 | help users recognize, diagnose and recover from errors | "Error 0x80" with no explanation or next step |
| 10 | help and documentation | no answer to "where do I find my rate?" |

Under error prevention, the reference shows a credit-card number as one 17-digit run: 09121018765242652. It is a good example of the problem. A run that long is hard to read back and easy to mistype. Two fixes apply:

1. **Format the field.** Show the number in groups of four as the user types (lesson 1's chunking).
2. **Check it before submitting.** Card numbers end in a check digit computed by the **Luhn algorithm**. A single mistyped digit, or most swaps of two neighbouring digits, makes the check fail, so the form can catch the error at once.

The reference's sample number fails the Luhn check [ran]. A real form would reject it as typed.

**The Luhn check.** Start from the rightmost digit. Double every second digit, and subtract 9 from any result above 9. Add up all the digits. The number is valid when the total is divisible by 10. Example: 79927398713 is valid; change its last digit to 0 and it fails.

## The eight golden rules

The second list in the reference is Ben Shneiderman's eight golden rules of interface design:

1. Strive for consistency.
2. Enable frequent users to use shortcuts.
3. Offer informative feedback.
4. Design dialogues to yield closure: tell users when a sequence is complete.
5. Offer simple error handling. Later editions put it as "prevent errors".
6. Permit easy reversal of actions.
7. Support an internal locus of control: users start actions, and the system responds as expected.
8. Reduce short-term memory load.

The two lists overlap heavily. For example, rules 1 and 4 match heuristic 4, rule 3 matches heuristic 1, and rule 8 matches heuristic 6. Use one list per review, so that evaluators classify problems the same way.

Under rule 8, the reference says people hold "around five items" in short-term memory. Lesson 1 gave 7 ± 2 (Miller) and about 4 chunks (later work). The figures differ because they measure different things. The design rule is the same either way: keep the load small, and show options instead of asking users to remember them.

## Running a heuristic evaluation

The reference's eight steps:

```
1 decide what to test ──▶ 2 know the users and their goals ──▶ 3 pick 3–5 evaluators
──▶ 4 choose 5–10 heuristics ──▶ 5 brief evaluators on the tasks
──▶ 6 first walkthrough (get the feel) ──▶ 7 second walkthrough (log problems) ──▶ 8 debrief
```

Two details make the method work:

- **Evaluators work alone first.** Independent passes find different problems. They only merge their lists at the debrief.
- **Three to five evaluators.** One evaluator typically finds only about a third of the problems. The return falls off quickly after five, the same flattening curve as lesson 3's test-user formula.

**Pros**, from the reference: it is fast and cheap, and it finds problems early, before users see the product. **Cons**: it depends on the evaluators' expertise, it rests on assumptions about what good usability is, and it raises false alarms. A heuristic evaluation complements testing with real users; it does not replace it.

## Severity: from a list to a decision

A debrief usually produces dozens of problems. To decide what to fix first, each evaluator rates each problem on Nielsen's 0–4 severity scale:

| rating | meaning |
|---|---|
| 0 | not a usability problem |
| 1 | cosmetic: fix if time allows |
| 2 | minor: low priority |
| 3 | major: important to fix |
| 4 | catastrophe: must fix before release |

Average the ratings across evaluators, then rank the problems by that mean. A single evaluator's rating is unreliable. The mean of three to five evaluators is much steadier. Exercise 2 builds this ranking.

Example with three evaluators:

| problem | ratings | mean |
|---|---|---|
| no confirmation after Save | 3, 4, 3 | 3.33 |
| provider name misspelt on one screen | 1, 2, 1 | 1.33 |
| "Calculate" hidden below the fold | 3, 2, 3 | 2.67 |

Fix order: confirmation first, then the hidden button, then the typo.

## Risk, stress and attention

The reference ends with how a representation, such as a chart or a dashboard, affects people:

- **Risks:** misinterpretation, cognitive overload, biased or distorted visuals, and exposing sensitive data.
- **Stress:** frustration from clutter, pressure on decisions, time limits, and barriers for users with disabilities.
- **Attention:** visual hierarchy through contrast, colour and layout; removing distractions; simplifying complex data; and intuitive navigation.

These map onto the heuristics as well. Overload breaks heuristic 8, and a misleading chart breaks heuristic 2. Inaccessible colour, from lesson 1, adds stress for the users it excludes.

## Summary

- Nielsen's ten heuristics and Shneiderman's eight golden rules overlap. Pick one list per review.
- Error prevention beats error messages: format fields and check them, for example with the Luhn digit.
- Use 3–5 evaluators who work alone and walk through the interface twice, then debrief.
- Rate each problem 0–4, average across evaluators, and fix in order of the mean.
- A heuristic evaluation is cheap and early, but it can miss problems or raise false ones. Test with users too.
