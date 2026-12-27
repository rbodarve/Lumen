---
id: w31-02-answering-a-peer-review
title: "Answering a peer review: from reviewer comments to a revision plan"
week: 31
order: 2
minutes: 40
objectives:
  - read a review form and its decision, and say what 'major revisions' commits the authors to
  - turn each reviewer comment into a concrete change that a reader could check
  - check whether later drafts addressed each comment
  - write a response to reviewers that answers every point, including the uncomfortable one
sources:
  - {id: nu-ccadmacl, scope: "Paper/Submission and Review/M0034-Review Report.pdf (general evaluation of the paper, overall evaluation, reviewer comments 1 to 5)"}
  - {id: nu-ccadmacl, scope: "Paper/Drafts (the earliest draft submitted for review with its Table 1 of genre classes, and the later drafts)"}
  - {id: nu-ccadmacl, scope: "Scratch Code/anal.py and anal2.py (perform_pca_analysis, combined features with genre columns, analyze_clusters)"}
verified: false
---
# Answering a peer review: from reviewer comments to a revision plan

The paper was submitted to MLMI 2025 (the name on the review form) as its earliest draft, "Genre Prediction of Television Show Posters: An Unsupervised Learning Approach…". The folder holds the review report. Reading a review is a skill of its own: the comments are short, the reviewer's real concern is often one level deeper than the words, and the response decides whether the second round goes well. This lesson works through the report and checks the later drafts against it.

## The form and the decision

The reviewer rated six criteria on a five-point scale:

| Criterion | Rating |
|---|---|
| Integrity | Average |
| Innovation | Below average |
| Appropriateness of methods | Average |
| Graphics and tables | Below average |
| Presentation and English | Average |
| Match to conference topic | Excellent |

The decision is "Revise with major revisions and review again". That is not a rejection. It means the reviewer sees a paper worth publishing but wants substantial changes, and will read the next version. Every comment needs either a change or a reasoned reply.

The two weakest ratings point at the work ahead: innovation (what is new here?) and graphics and tables (do they help the reader?).

## The five comments, and what each asks for

**1. More references on poster-based genre prediction, with their drawbacks; merge subsections 1.1 and 1.2 into the introduction.** The deeper request: justify the method. A related-work section that only lists studies does not motivate anything. For each study, say what it did and what it left open; the gap you fill should fall out of those drawbacks. This also answers the low innovation rating.

**2. Show example posters with their genres.** A study of poster colours with no poster in it asks the reader to imagine the data. A figure with six posters, their genres and their RGBW means would make the features concrete.

**3. Table 1 leads to a wrong interpretation; two columns have the same meaning.** In the submitted draft, Table 1 lists IMDb's 27 genres in two side-by-side column pairs, "Genre Class | Genre Name | Genre Class | Genre Name". A reader sees four columns and looks for four kinds of information. The fix is a single two-column list, or better, one row per genre with its count in the sample, which also shows the class imbalance that week 26 found.

**4. Explain the differences between the clustering algorithms.** The draft describes each method in one sentence. The reader needs the differences that matter for the results: k-means and Ward assume compact, round groups; DBSCAN finds dense regions of any shape and labels noise; Gaussian mixtures fit elliptical, overlapping groups; BIRCH summarizes large data in a tree before clustering. Those differences explain why the methods score differently.

**5. Clustering is unsupervised, but the paper tries to classify genre; what is the objective and the output?** This is the central comment, and the one the title invites (week 29). The honest answer is: the study does not classify. It asks whether poster colour features form groups, and then measures how well those groups align with IMDb genres. The output is a set of clusters and alignment scores, not a genre label per poster.

## Did the later drafts address them?

Comparing the later drafts in the folder with the comments:

| Comment | In the later drafts |
|---|---|
| 1. References and drawbacks | Partly: a related-literature section now cites CNN and deep-network studies on posters, with a short gaps paragraph |
| 2. Example posters | Not addressed: no figure shows a poster |
| 3. Table 1 | Only in the "Attributes" draft, whose Table I is now explained variance; the "Genres" draft and "Using Clustering and PCA to Predict TV Show" keep the same four-column genre table |
| 4. Algorithm differences | Still a sentence or two per method plus its parameters |
| 5. Objective and output | Partly: the "Attributes" draft says it aims to "analyze genres" and indexes "Genre Analysis"; the other IEEE drafts still aim to "analyze and predict genres" with "Genre Prediction" as an index term |

A response letter would have to explain items 2 and 4, and say which draft settles items 3 and 5.

## Comment 5 and the code

Answering comment 5 honestly needs one more check: which version of the code produced the reported results? The paper says genre is excluded from PCA and clustering, "ensuring an unbiased cluster group". The scratch folder holds two scripts:

- `anal2.py` runs PCA on the six colour and metadata columns and clusters the principal components only. Genre never enters.
- `anal.py` builds one-hot genre columns, keeps them out of the PCA, and then appends them to the principal components before clustering. Its function returns this combined table, and the calling code stores it in a variable named `X_pca`, so the name hides that genres are inside.

Clusters from `anal.py` partly reflect genre by construction, and their alignment with genre is circular, the same trap week 27 found in the poster app. The figures folder has a results file titled "WITHOUT using genre information", which suggests the authors knew of both versions. The response should state which version produced every table, and only the genre-free version supports the paper's claim.

## Writing the response

A response to reviewers has a simple, strict form:

1. Thank the reviewer once, briefly.
2. Quote each comment, then answer it directly: what changed, and where (section, table, figure, page).
3. If you do not make a requested change, say so and give the reason.
4. Never answer a comment with only "done".

For comment 5, a good answer is short: "We agree that the title and abstract implied classification. The study is unsupervised: it tests whether colour features form clusters and measures their alignment with IMDb genres. We changed the title to …, rewrote the objective in Section I, and removed 'prediction' from the conclusion. All reported clusters were computed without genre information (script version noted in Section III)."
