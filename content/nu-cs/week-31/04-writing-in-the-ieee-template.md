---
id: w31-04-writing-in-the-ieee-template
title: "Writing in the IEEE conference template: rules the drafts broke"
week: 31
order: 4
minutes: 40
objectives:
  - apply the template's rules for titles, abstracts and abbreviations
  - typeset, number and cite equations the way the template asks, instead of pasting them as pictures
  - place captions, labels and cross-references for figures and tables correctly in LaTeX
  - prepare a double-blind submission with the ACM template
sources:
  - {id: nu-ccadmacl, scope: "Paper/Templates/conference_101719.pdf (title note, abstract warning, abbreviations and acronyms, units, equations, LaTeX-specific advice, some common mistakes, figures and tables, references)"}
  - {id: nu-ccadmacl, scope: "Paper/Templates/IEEEtran_HOWTO.pdf (the title page, citations, equations, figures, tables)"}
  - {id: nu-ccadmacl, scope: "Paper/Templates/template.pdf (ACM submission template: double-blind review note)"}
verified: false
---
# Writing in the IEEE conference template: rules the drafts broke

The paper's templates folder holds the IEEE conference template, the long IEEEtran HOWTO that documents the LaTeX class, and the ACM submission template. The drafts were written in the IEEE format. Comparing them with the template's own instructions gives a practical checklist, because each rule below is one that at least one draft or reference broke.

## Title and abstract

The template's title placeholder carries a note: subtitles are not captured in IEEE Xplore and should not be used. The earliest draft's title, "Genre Prediction of Television Show Posters: An Unsupervised Learning Approach using Principal Component Analysis, Clustering and Mapping", is a title plus a subtitle. In the indexed record, everything after the colon would be lost or garbled. A single title of moderate length is safer.

The abstract carries a warning in capitals: no symbols, special characters, footnotes or math in the title or abstract. The abstract also must be complete; week 26 found a draft whose abstract still had blanks for its scores.

Two smaller rules:

- **Define each abbreviation at its first use in the text,** even if the abstract already defined it, because readers often skip the abstract. PCA, DBSCAN, BIRCH, GMM, NMI and ARI all need this.
- **Write a zero before a decimal point:** 0.25, not .25.

## Equations

The template's rules for equations are strict and simple:

1. Typeset equations; number them consecutively.
2. Define every symbol right before or after the equation.
3. Refer to an equation as "(1)", not "Eq. (1)" or "equation (1)", except at the start of a sentence: "Equation (1) is …".
4. Use soft cross-references (`\eqref{...}`) so numbers update when equations move.
5. Do not use the old `eqnarray` environment; use `align` or IEEEtran's `IEEEeqnarray`.

The drafts break several of these. One draft shows the adjusted Rand index as "Fig. 1. Adjusted Rand Index (ARI) Equation": an equation pasted as a picture, numbered as a figure. In the text extraction of the drafts, the Calinski-Harabasz index appears as words divided by words ("between − clusterdispersion over within − clusterdispersion"). A typeset equation with defined symbols is both clearer and searchable.

## Figures and tables

The template asks for figure captions below figures and table heads above tables, and the abbreviation "Fig. 1" even at the start of a sentence. Two LaTeX details matter:

- **Put `\label` after `\caption`.** The template warns that a label placed before the caption picks up the last counter that was cross-referenced (often the section), so "Table \ref{...}" prints the wrong number.
- **Let LaTeX number the tables.** IEEEtran numbers tables with Roman numerals (TABLE I, TABLE II). A draft that types "Table 1" by hand in the text, next to an automatic "TABLE I" head, gets out of step the first time a table is added or moved. Some drafts mix both styles.

Figures and tables must be readable in print. The template asks for 8-point figure labels, axes labelled with words rather than symbols, and units in parentheses. The review's low rating for graphics and tables (lesson 02) is the reader's side of the same rule.

## Words the template warns about

The template's list of common mistakes includes "principal" versus "principle". It is a principal component (the main one), not a principle component. One of the references, the course-project poster on TV ratings, writes "principle components". Others on the list worth checking in any ML paper: "data" is plural in IEEE style, "i.e." means "that is" and "e.g." means "for example", "affect" (verb) versus "effect" (noun), and no period after "et" in "et al.".

## Citations

Cite with `\cite{key}`, and put several keys in one command, `\cite{a,b,c}`, so that, with `\usepackage{cite}` (as the HOWTO advises), adjacent numbers are sorted and printed as [1]–[3]. Use BibTeX with the `IEEEtran.bst` style instead of typing references by hand; it formats authors, titles and venues consistently and orders them by first citation.

## Double-blind submission

The ACM template is a single-column format for submission. Its key instruction: if the review is double-blind, remove author names and affiliations, remove acknowledgements, and do not cite your own earlier work in a way that reveals who you are. Submissions that identify the authors can be rejected without review. Check the venue's rules before you add the author block.

```latex
\begin{equation}
s(i) = \frac{b(i) - a(i)}{\max\{a(i),\, b(i)\}}
\label{eq:silhouette}
\end{equation}
where $a(i)$ is the mean distance from point $i$ to the other points in its
cluster and $b(i)$ is the mean distance to the points of the nearest other
cluster. Averaging \eqref{eq:silhouette} over all points gives the score in
Table~\ref{tab:scores}.

\begin{table}[!t]
\caption{Clustering scores for k-means}
\label{tab:scores}
\centering
\begin{tabular}{lccc}
k & Silhouette & Davies-Bouldin & Calinski-Harabasz \\
\hline
2 & 0.323 & 1.152 & 18141 \\
5 & 0.304 & 0.996 & 14731 \\
\end{tabular}
\end{table}
```
