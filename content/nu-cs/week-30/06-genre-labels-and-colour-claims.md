---
id: w30-06-genre-labels-and-colour-claims
title: "Genre labels and colour claims: what the references can support"
week: 30
order: 6
minutes: 45
objectives:
  - explain why genre labels are noisy and multi-valued, and what that does to any genre score
  - turn a qualitative colour claim about posters into a measurable feature and a test
  - see which design claims mean colour values can and cannot test
  - decide what each reference in a literature review actually supports
sources:
  - {id: nu-ccadmacl, scope: "Paper/References/Abbott Kim Genre classification.pdf (introduction: genre as grouping by subject, format, style or purpose; issues to be considered)"}
  - {id: nu-ccadmacl, scope: "Paper/References/Fagerholm_Cecilia.pdf (genres and movies with the chosen films, colour terminology, similarities within and between genres, main differences between the genres, conclusion)"}
  - {id: nu-ccadmacl, scope: "Paper/References/IJCRT2104494.pdf (abstract, literature survey, proposed work, requirement analysis)"}
verified: false
---
# Genre labels and colour claims: what the references can support

Three of the paper's references are not machine learning experiments. One is a short guide on genre classification by two digital-curation researchers. One is a bachelor's thesis in digital communication on colour in movie posters. One is a journal paper on TV show popularity. Each supports something different, and a literature review has to say what. This lesson reads them for that purpose and turns one of them into a test you could run.

## What a genre label is

The genre guide defines genre classification as grouping objects by shared subject, format, style or purpose. It stresses that genre is not a well-defined notion for documents, that it depends on why the grouping is made, and that existing labels are inconsistent.

Film genre has the same problem. "3D animation" names a technique, "romantic comedy" names a tone and a plot pattern, and "science fiction" names a setting. A film can be all three. The colour thesis shows this from the inside: its author files Wall-E under 3D animation although it is equally science fiction, and lists The Dark Knight among the science fiction films, a choice many viewers would dispute.

For a project that compares clusters with genres, this sets limits:

- **Labels are multi-valued.** Most posters carry two or three genres, so "the" genre of a poster is a choice the analyst makes (week 26 found the paper keeping the alphabetically first one).
- **Labels are noisy.** If two careful annotators disagree on a film's genre, no clustering can agree with both. The best achievable purity or NMI is below 1 even for a perfect method.
- **Labels follow purpose.** IMDb genres are chosen to help people find films, not to describe poster design. There is no reason to expect visual clusters to follow them closely.

A weak cluster-genre match (NMI 0.019 in the paper) is therefore not surprising, and it does not show that posters lack visual structure. It shows only that the structure does not follow IMDb's labels.

## The colour thesis: hypotheses, not findings

The thesis studies four genres with five hand-picked films each: 20 posters in total. Its main conclusions:

| Genre | Claimed colour character |
|---|---|
| Romantic comedy | light, dominated by white, many warm colours |
| Science fiction | the darkest genre, cool colours, warm accents for text and depth |
| Action | close to science fiction, warmer, earthy colours, fire and explosions |
| 3D animation | bright, dominated by blue, nature colours |

The author is clear that the use of colour in genre posters is "not an exact science". Twenty chosen posters cannot establish a pattern for a genre: the choice of films, the choice of one poster per film, and the reading of each poster are all the author's. That is fine for a design thesis. For a machine learning paper, these are hypotheses that an automatic measurement on thousands of posters can test.

## From claim to measurement

Take "romantic comedy posters are lighter than science fiction posters". A measurement needs three decisions:

1. **A feature.** Mean lightness: the mean of the red, green and blue values of every pixel, divided by 255. Compute the sum in a wide integer or float type; uint8 arithmetic wraps around at 256 (week 25).
2. **A comparison.** The difference in mean lightness between the two genres' posters.
3. **A test.** A permutation test: shuffle the genre labels many times, recompute the difference each time, and count how often a shuffled difference is at least as large in absolute value as the real one. That share is the p-value. With thousands of posters, also report the size of the difference, since tiny differences become "significant" (week 26).

"3D animation posters are dominated by blue" needs a different feature: the share of pixels whose blue value is the largest of the three channels, or a hue histogram.

## What mean colour values cannot test

The paper's features are the mean red, green, blue and white values of each poster. Means can test lightness and overall tint. They cannot test the thesis's subtler claims: warm accents on text, colour contrast, or the difference between a dark poster with one bright figure and an evenly mid-grey poster, which can have the same mean. Colour histograms, dominant-colour palettes (k-means on the pixels of one image) or contrast measures would be needed. A literature review that cites the thesis should say which of its claims the study's features can reach.

## A reference with no results

The TV popularity paper's abstract says machine learning algorithms "can be employed to build a model with high accuracy". The paper describes a proposed system, the hardware and software, the dataset choice and the evaluation metrics, but reports no model and no accuracy. It also advises applying many algorithms and choosing the one with the best metrics, which without a separate test set is the selection optimism of lesson 02. It can be cited as an example of a planned approach. It cannot be cited as evidence that high accuracy is achievable.

## Citing by what a source supports

| Reference | Can support | Cannot support |
|---|---|---|
| Genre guide | genre is defined by purpose and labels are inconsistent | any numeric result |
| Colour thesis | specific, testable design hypotheses for four genres | that the patterns hold across a genre |
| Popularity paper | a proposed pipeline for IMDb data | that the pipeline works |

```python
import numpy as np

def permutation_p(a, b, n_perm=2000, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    observed = abs(a.mean() - b.mean())
    pooled = np.r_[a, b]
    count = 0
    for _ in range(n_perm):
        rng.shuffle(pooled)
        count += abs(pooled[:len(a)].mean() - pooled[len(a):].mean()) >= observed
    return (count + 1) / (n_perm + 1)
```
