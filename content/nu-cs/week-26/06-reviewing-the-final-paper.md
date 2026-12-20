---
id: w26-06-reviewing-the-final-paper
title: "Reviewing a final paper: PCA tables, cluster scores and claims"
week: 26
order: 6
minutes: 55
objectives:
  - apply the Kaiser criterion and the cumulative variance rule correctly, and tell them apart
  - tell from a table whether it shows PCA weights or loadings
  - read the correlation of two features from the eigenvalues of their components, instead of from the signs
  - judge purity, NMI and ARI against a baseline, and check that a conclusion follows from the numbers
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/ML Final Paper.pdf (abstract, III.A data collection, III.C setup, III.D algorithms, IV.A Tables I and II, IV.B Figures 1 and 2, IV.C Table III, V conclusion, references)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/ML 2 Finals.pdf (final presentation slides: section headers, conclusion paragraph, results slide titles)"}
verified: false
---
# Reviewing a final paper: PCA tables, cluster scores and claims

The final folder ends with the project's paper and slides. The question is clear: do TV poster colours, together with year and rating, form clusters that line up with genre? The paper keeps genre out of the clustering and tests it afterwards with external scores. That design is right. This lesson reviews the rest the way a careful reader would: number by number. The aim is to learn the checks, not to grade the authors.

## 1. Two different rules for the number of components

The paper keeps three components, with explained variance ratios 0.5443, 0.1747 and 0.1580 (Table I). It says three are needed "to reach the minimum threshold of 80 percent according to the Kaiser Criterion".

These are two different rules:

- **Cumulative variance rule:** keep components until their ratios add up to a target such as 80%. Here 0.5443 + 0.1747 + 0.1580 = 0.877, so three components pass, and two (0.719) do not.
- **Kaiser criterion:** on standardised data, keep components whose **eigenvalue** is above 1, that is, components that hold more variance than one original feature.

With 6 standardised features, eigenvalue = ratio × 6. That gives 3.27, 1.05 and 0.95. Kaiser keeps **two** components, not three. Either rule is fine, but the paper should name the one it used.

## 2. Weights or loadings?

Table II is labelled "feature loadings". Square the six numbers in each column and add them up: every column gives 1.000. That is the mark of `pca.components_`, the unit-length weights. Loadings (weights × √eigenvalue, see week 25 lesson 05) would have column lengths √3.27 ≈ 1.81, √1.05 and √0.95. The project's own code computes loadings with the √eigenvalue factor, so the table and the code disagree. A reader can catch this in one minute.

## 3. Read correlations from eigenvalues, not from signs

Table II shows that PC1 is all colour (weights near 0.5 on r, g, b and w, near 0 on rating and year). PC2 and PC3 are almost pure rating and year:

| | rating | year |
|---|---|---|
| PC2 | −0.70 | +0.71 |
| PC3 | +0.71 | +0.70 |

The paper reads PC2 as "a negative relationship between rating and year" and PC3 as "a positive relationship". Both cannot be true. In fact, two standardised features that barely correlate with the rest (as here) always produce these two directions, (1, −1) and (1, 1), whatever their correlation with each other. The signs say nothing.

The information is in the **eigenvalues**. For two standardised features with correlation r, the (1, 1) direction has eigenvalue 1 + r and the (1, −1) direction has 1 − r. Here PC2, the (1, −1) direction, has eigenvalue 1.05 and PC3 has 0.95. So 1 − r ≈ 1.05 and r ≈ −0.05. Rating and year are almost **uncorrelated**. That is a useful finding, and it is the opposite of what the text claims.

## 4. Scores need a baseline

Figure 2 picks k-means with k = 2: silhouette 0.322, Davies-Bouldin 0.996, Calinski-Harabasz 18 008. Since PC1 has positive weights on all four colour means, it measures overall brightness. The text describes a "hard line in the middle when PC1 is zero". So the two clusters are dark posters and bright posters. A silhouette of 0.32 means weak structure. The Calinski-Harabasz index grows with the number of points, so 18 008 means nothing without a comparison.

Table III gives NMI 0.019, ARI 0.008 and purity 0.337. NMI and ARI near 0 say the clusters and genres are almost independent. Purity needs a baseline. With one single cluster, purity equals the share of the most common genre. Purity can never be lower than that share. If about a third of the shows share one genre, 0.337 is no better than not clustering at all. The paper should report that share next to the purity.

## 5. Claims must follow from the numbers

The conclusion says the study "established significant categories, allowing for effective targeted marketing". It also says genre mapping "is not an effective tool", and then that the results show visual features "can predict the genre". The numbers support only the second sentence: colour clusters do not line up with genre. A clean negative result is a valid finding. State it plainly, and do not add a positive claim that the tables do not support.

Smaller points a reviewer would mark:

- **The abstract has blanks.** "The results show that has the highest Silhouette Score (), Davies-Bouldin Index (), ...", and the last sentence stops after "the genre". Write the abstract last, from the final tables.
- **The column count.** The metadata is said to have "7 columns", but the list has six names. That matches the scraper's 7-name header with 6 values (lesson 03). Check the file, not the header.
- **Methods that were not used.** The setup lists "cross-validation, and error metrics". Neither appears in the results. Only list what you used.
- **DBSCAN.** It "just has one cluster, which is understandable since it's based on density". One cluster means that eps is too large for this data. It is a tuning result, not a property of density methods.
- **Sources for the methods.** All five algorithms are described from one blog post. Cite the scikit-learn documentation or the original papers.

## 6. The slides

In the slide text, the conclusion paragraph appears four times: on the Introduction, Methodology, Conclusion and one more slide. The results slides have only titles in the text, so their content was in images. Each slide needs its own message: the question on the Introduction slide, the pipeline on the Methodology slide, and the numbers from Tables I to III on the results slides. Week 25's presentation rubric gives 40% to content, so repeated text costs the most points there.
