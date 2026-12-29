---
id: w52-03-dota2-preprocessing-and-analysis
title: "One player's Dota 2 matches: cleaning, then honest comparisons"
week: 52
order: 3
minutes: 45
objectives:
  - combine weekly CSV files whose columns differ, and record what each cleaning step removed
  - check a derived label (win) against the fields it comes from
  - read a win-versus-loss t-test and Cohen's d, and say why they do not show cause
  - rank heroes by win rate without letting one-game heroes win the table
sources:
  - {id: nu-ccdatscl, scope: "Drive Export notebooks/DataSci Preprocessing.ipynb (12 weekly CSVs; column mismatch in week_7; inner concat 103 x 66; missing-value table; dropped columns; 4 rows without kills_per_min; win and radiant_win counts; hero and item names from the OpenDota API; identity columns dropped); Drive Export notebooks/Datasci Analysis.ipynb (99 matches, 37 heroes, win rate, KDA with deaths 0 -> 1, GPM and XPM summaries, matches and averages per calendar week, win-versus-loss means, Welch t-tests with Cohen's d, hero usage and win-rate tables)"}
verified: false
---
# One player's Dota 2 matches: cleaning, then honest comparisons

## The data

The final project tracks one player's public Dota 2 matches, fetched from the OpenDota API (week 25 lesson 03 covered the fetching). Each weekly file holds one row per match: the player's hero, items, kills, deaths, assists, gold and experience per minute, and the result. Two notebooks follow: one cleans the files, one analyses them.

The data identifies a real person (account ID, display name). This lesson uses only totals and summary statistics from the saved outputs.

## Cleaning, step by step

| Step | Rows x columns | What happened |
|---|---|---|
| read 12 weekly CSVs | 103 rows | a `week` column is added from each file name |
| check columns | | week_6 and week_7 have extra columns (tower_kills, roshan_kills, damage_taken and more) |
| concat with `join='inner'` | 103 x 66 | keep only the columns that all weeks share |
| drop empty columns | 103 x 65 | `name` and `last_login` are 100% missing (a readable start time was added just before, so 66 + 1 − 2) |
| drop sparse columns | 103 x 61 | `party_id`, `party_size`, `permanent_buffs`, `region` are 57.3% missing |
| drop rows without `kills_per_min` | 99 x 61 | 4 rows, 3.88% |
| add names, drop IDs | 99 rows | hero and item names from the API; account ID and display name dropped |

Good choices in this pipeline:

- **It checks the columns before it combines them.** A plain `concat` would fill the extra columns of weeks 6 and 7 with NaN for the other 10 weeks. The inner join is a clear decision, and the notebook prints it.
- **It drops identity columns.** The account ID and display name do not help the analysis, and they identify a person.

Gaps to close:

1. **Why are 4 rows missing `kills_per_min`?** Missing values are rarely random. A match that ended early, or one the API did not fully parse, could be missing this field. Look at the 4 rows (duration, `lobby_type`) before you drop them, and report what they were.
2. **No duplicate check.** Weekly fetches can overlap, so one match can sit in two files. Run `df.duplicated('match_id').sum()` before anything else. The analysis later counts 99 unique match IDs in 99 rows, so there were none here, but the cleaning notebook never checks.
3. **Live API calls in the cleaning step.** The hero and item names come from the OpenDota API at run time. If the API changes or goes down, the same notebook gives a different file. Save the two lookup tables as CSV files once, and read them from disk.
4. **Check the label.** Both `win` and `radiant_win` show 51 True and 48 False. That is a warning sign. `radiant_win` says whether the Radiant team won. `win` should say whether **this player** won. They agree only when the player is on Radiant. The player is on Radiant when `player_slot` is below 128. A one-line crosstab tests it:

```python
is_radiant = df['player_slot'] < 128
pd.crosstab(df['win'], df['radiant_win'] == is_radiant)
```

All rows should fall on the diagonal: win = 1 exactly when the player's side won. The saved first rows show the player on both sides (slots 3 and 4, and slots 128 to 131), so equal counts across 99 matches would be a coincidence worth checking.

## What the summaries say

- 99 matches, 37 different heroes, 51 wins: a win rate of 51.52% [ran].
- Mean match length 42.6 minutes.
- **KDA** = (kills + assists) / deaths, with 0 deaths counted as 1 so that a deathless game does not divide by zero. Mean 3.35, median 2.67, maximum 12.67. The mean above the median again means a right skew.
- GPM: median 480, from 234 to 896. XPM: median 673, from 312 to 1263.

## Weekly trends from very few matches

The analysis groups matches by calendar week and plots weekly means. The weeks hold between 1 and 13 matches. The first week holds a single match. Its "weekly average" GPM of 834 is one game.

A weekly mean of 4 matches is mostly noise: the week of 2025-12-01 shows a KDA of 7.77 from 4 games. Two fixes:

- print the number of matches next to each weekly mean, and
- smooth over matches, not weeks: `df.sort_values('start_time')['calculated_kda_ratio'].rolling(10).mean()`.

## Win versus loss: significant, but not a cause

The saved results (51 wins, 48 losses):

| Metric | Win mean | Loss mean | Welch t | p | Cohen's d |
|---|---|---|---|---|---|
| KDA | 4.58 | 2.05 | 6.89 | <0.001 | 1.35 |
| GPM | 539.7 | 456.0 | 2.87 | 0.005 | 0.58 |
| XPM | 769.9 | 654.6 | 2.67 | 0.009 | 0.54 |

The tests are done correctly: Welch's t does not assume equal variances, and Cohen's d gives the size of the gap in standard deviations. A d of 1.35 is a large difference; 0.5 is medium.

The interpretation needs care:

- **These are outcomes of the match, not causes.** The winning side earns more gold and experience and dies less, *because* it is winning. A higher KDA does not show that playing for KDA wins games. The arrow can point either way.
- **One player.** The results describe this player's 99 games. They do not generalise to Dota 2 players.
- **A better question** uses only what is known early in the match, such as GPM at 10 minutes, to predict the result.

## Hero win rates: the one-game problem

The player used 37 heroes, and 18 of them only once. A hero played once has a win rate of 0% or 100%. So "Top 10 heroes by win rate" is mostly heroes with one lucky game, and "Bottom 10" mostly heroes with one unlucky game.

Two fixes:

1. **A minimum count.** Rank only heroes with at least 5 games. Seven heroes qualify; Tusk (15 games) and Legion Commander (12) lead.
2. **Shrinkage.** Pull each rate toward 50% as if every hero started with 10 extra games, 5 won: rate = (wins + 5) / (games + 10). One win in one game becomes 6/11 = 0.545. Legion Commander, 9 wins in 12 games (75%), becomes 14/22 = 0.636; Tusk, 8 wins in 15 (53.3%), becomes 13/25 = 0.52 [ran]. Legion Commander now ranks above the one-game heroes. Tusk, close to 50% over 15 games, ranks just below them. This is the mean of a Beta(5, 5) prior updated with the hero's games.

## Summary

- Record every cleaning step with its row and column counts, and look at rows before you drop them.
- Check for duplicate match IDs, save API lookups to disk, and test derived labels with a crosstab.
- Weekly means of 1 to 13 games are noisy; show n or smooth over matches.
- Win/loss gaps in KDA, GPM and XPM are large (d up to 1.35) but are results of winning, and they describe one player.
- Rank win rates with a minimum game count or with shrinkage toward 50%.
