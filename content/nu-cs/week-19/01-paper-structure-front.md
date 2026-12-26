---
id: w19-01-paper-structure-front
title: "Writing a machine-learning paper, part 1: abstract, introduction and related work"
week: 19
order: 1
minutes: 40
objectives:
  - list the sections of an IEEE-style machine-learning paper and the question each one answers
  - write an abstract that states problem, method, main number and meaning
  - build an introduction that ends in a precise problem statement or research questions
  - write a related-work section that compares and finds a gap, instead of summarising papers one by one
sources:
  - {id: nu-ccmaclrl, scope: "Week 12/Machine_Learning_Paper_Guide.pdf (abstract, introduction, review of related literature)"}
  - {id: nu-ccmaclrl, scope: "Week 12/ieee-conference-template.pdf (section structure, index terms, references)"}
  - {id: nu-ccmaclrl, scope: "Week 12/Predicting song popularity based on Spotify s audio features insights from the Indonesian streaming users.pdf (abstract, research questions, literature review)"}
verified: false
---
# Writing a machine-learning paper, part 1: abstract, introduction and related work

The course project ends in a paper (week 18, lesson 6). The course's paper guide is written inside the IEEE conference template, as a
sample paper on loan approval with SVMs whose sections ask the questions you must answer. This lesson covers the front half; lesson 2
the method; lesson 3 the results.

## The skeleton

```
Title, authors, affiliations
Abstract  ·  Index Terms
I.   Introduction            why it matters, what exactly you solve
II.  Review of related work  what others did, where the gap is
III. Methodology             data, preprocessing, setup, algorithms, training, metrics, baselines
IV.  Results and discussion  numbers, comparisons, meaning
V.   Conclusion              answers, contribution, limits, future work
References
```

Each section answers one question for a reader who is deciding whether to trust you. Write the sections in a different order than you
read them: methodology and results first (they are facts you already have), then introduction and conclusion, and the abstract last.

## The abstract

The guide asks for a self-contained summary: problem, approach, key findings and significance. A reader who stops after the abstract
should still know what you did and what you found. A four-sentence pattern works:

1. **Problem:** what you predict, from what, and why it matters.
2. **Method:** the models, the data and the key design choice.
3. **Result:** the main number, *with its comparison* ("accuracy 0.950 against 0.858 for always predicting the majority class").
4. **Meaning:** what the result implies, including its limit.

A number without a comparison tells the reader nothing. Is an RMSE of 24 on a 0–100 scale good? Only a baseline can say. In lesson 4, a constant prediction does better.

Index terms (keywords) come right after: 4–6 terms a search engine should match, such as "random forest, song popularity, Spotify".
The guide's own template still lists the placeholder terms "component, formatting, style, styling, insert". Replace them.

## The introduction

The guide asks for at least five sentences. Its questions form a funnel from broad to narrow:

```
broad context and why it matters (with a number or trend)
  → the specific problem
    → why current solutions fall short
      → who is affected and who would use a solution
        → your proposed solution and your contribution
```

End the introduction with something precise enough to test. The published Spotify paper in the course folder does this well. Its
introduction closes with three numbered research questions: how well audio features predict popularity, how popular and less popular
songs differ, and which ten features matter most for the best classifier. Every later section answers one of them. Compare that with the aim in
lesson 4's project paper, "to determine the development of the song popularity prediction", which no experiment can confirm or refute.

## Related work

The guide splits this section into four parts: key concepts and history, relevant papers, the current state of the art, and prior
attempts at the same problem. The common failure is a list: "Author A did X. Author B did Y." The guide's real question is *how each
study relates to yours*: does it inform, contrast with or complement your work?

The Spotify paper's review shows the comparative style. It reports what earlier studies found *as numbers*: one study with about 1 000
Spotify songs explained only 20.2% of the variance in popularity (R² = 0.202), and another reached 72.8% accuracy classifying popular
versus unpopular songs in Indonesia, from only 200 songs. It then notes that the important features differ between countries. That sets up its gap: the
Indonesian market needs its own analysis. Write your review so that the last paragraph names the gap your paper fills.

## References

The IEEE style numbers references in order of first citation, [1], [2] ..., and lists them in that order:

```
[3] H. S. Saragih, "Predicting song popularity based on Spotify's audio features: insights from the
    Indonesian streaming users," Journal of Management Analytics, vol. 10, no. 4, pp. 693-709, 2023.
```

Authors as initials then surname; the title in quotation marks; the venue in italics (in the paper); volume, number, pages, year. The
project specification asks for at least three references to published papers or book sections. A blog post or a dataset page can be
cited too, but it does not count as a published paper.

## Common mistakes

- An abstract with no numbers, or numbers with no comparison.
- An aim that cannot be tested.
- Related work as a list of summaries with no comparison and no gap.
- Template placeholders left in the final paper.
