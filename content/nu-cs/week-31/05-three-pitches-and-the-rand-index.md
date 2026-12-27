---
id: w31-05-three-pitches-and-the-rand-index
title: "Three project pitches: does the metric fit the question?"
week: 31
order: 5
minutes: 40
objectives:
  - explain why the Rand index and the adjusted Rand index need ground-truth labels
  - show that the Rand index of two random labelings is far above zero, and that the adjusted index is not
  - spot a pitch whose title, method and metrics answer different questions
  - list the data limits a pitch should state before any modelling
sources:
  - {id: nu-ccadmacl, scope: "Presentations/Pitch_Dota2HeroRoles.pdf (three pitches: hero roles in Dota 2 based on facets picked, sentiment analysis on descriptions of the IMDb top 250 TV shows, cluster analysis on the 2023-2024 PBA Commissioners Cup; rationale, data, pre-processing, algorithms, metrics used)"}
verified: false
---
# Three project pitches: does the metric fit the question?

The presentations folder holds a finals pitch deck with three candidate projects. Each pitch has the same five slides: rationale, data, pre-processing, algorithm and metrics. That makes them easy to compare and easy to audit. A pitch is the cheapest moment to fix a project, because nothing has been built yet.

## The three pitches

| | Question | Data | Method | Metrics |
|---|---|---|---|---|
| A | Which roles do Dota 2 heroes play, given the facet picked? | OpenDota matches since the patch that added facets | normalize, PCA by explained variance, k-means | Rand index, "adjusted rank index" |
| B | Sentiment of the descriptions of IMDb's top 250 TV shows | the top 250 list as of 30 January 2025 | NLTK, latent Dirichlet allocation | coherence, topic diversity, coverage, stability, perplexity |
| C | Groups of players in the 2023-2024 PBA Commissioners Cup | per-game player statistics from a basketball statistics site | normalize, PCA, DBSCAN | Rand index, "adjusted rank index" |

## External metrics need labels

The Rand index (RI) and the adjusted Rand index (ARI) compare two labelings of the same items. In a clustering project, one labeling is the clusters and the other must be known labels: ground truth. Pitches A and C use them, so each must say what the labels are.

- For A, the game itself tags heroes with roles (carry, support, and so on). Those tags could be the reference. But then a high ARI means the clusters rediscovered the official roles, which is not news, and a low ARI is ambiguous: either the clustering failed, or facets really change roles. The pitch needs to decide which result would answer its question before it runs anything.
- For C, player positions could be the labels. The same tension applies.

If no labels exist, external metrics cannot be computed, and the project must use internal ones (silhouette, Davies-Bouldin) or a qualitative check of what each cluster contains.

Pitches A and C both call the second metric the "adjusted rank index". It is the adjusted Rand index, named after William Rand. Small naming slips in a pitch make reviewers wonder what else is loose.

## Why only the adjusted index

The Rand index counts pairs of items. For every pair, the two labelings either agree (both put the pair together, or both put it apart) or disagree. RI is the share of pairs on which they agree.

The catch: with several clusters, most pairs are apart in both labelings by chance. For two independent random labelings with k equal clusters, a pair agrees with probability (1/k)² + (1 − 1/k)². That is 0.50 for k = 2, 0.68 for k = 5 and 0.82 for k = 10. A simulation confirms these values: 1,000 items, two labelings drawn uniformly with `numpy.random.default_rng(0)`, gives Rand indices of 0.500, 0.679 and 0.820, and an ARI of 0.00 for all three.

The ARI subtracts the agreement expected by chance and rescales, so random labelings score about 0 and identical labelings score 1. Report the ARI; reporting the RI alone invites a reader to mistake 0.8 for success.

## Pitch B: three questions in one slide

Pitch B's title says sentiment analysis. Its method, latent Dirichlet allocation, is topic modelling: it describes each document as a mix of topics and each topic as a mix of words. Its metrics (coherence, topic diversity, coverage, stability, perplexity) evaluate topics. None of them measures sentiment.

Either question is fine, but the pitch must choose. For sentiment, the method would be a sentiment lexicon (NLTK includes VADER) or a classifier, and the evaluation would need labelled examples. For topics, the title should say topics, and the data limits matter: 250 short descriptions are a small corpus for LDA, and perplexity is known to disagree with how coherent people find the topics, so coherence and a reading of the top words per topic are better guides.

## Data limits a pitch should state

- **A:** how many matches per hero after the facet patch, which game modes and skill brackets, and how the OpenDota API's rate limits shape the collection time (week 25 estimated 55.6 hours for one collection plan).
- **B:** the list changes daily; fix the date (the pitch does) and save the snapshot.
- **C:** one conference of a 12-team league gives a few hundred players at most, and per-game averages from a player with two games are noise. Set a minimum number of games or minutes. Check the statistics site's terms for scraping.

```python
from itertools import combinations

def rand_index(a, b):
    agree = total = 0
    for i, j in combinations(range(len(a)), 2):
        agree += (a[i] == a[j]) == (b[i] == b[j])
        total += 1
    return agree / total
```
