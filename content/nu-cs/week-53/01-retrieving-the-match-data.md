---
id: w53-01-retrieving-the-match-data
title: "Retrieving the Dota 2 data: rate limits, a player search, and selection bias"
week: 53
order: 1
minutes: 40
objectives:
  - read an API client that sleeps between calls and retries on HTTP 429, and say what it lacks
  - explain how filtering players on steady weekly playtime biases a study of consistency
  - map timestamps to study weeks and see why calendar weeks give a different count
  - list what a reproducible, privacy-aware retrieval step saves and leaves out
sources:
  - {id: nu-ccdatscl, scope: "Final Project (Dota 2 Performance)/Code/Retrieve_data.ipynb (date window, make_request with 1.1 s sleep and 429 retry, get_candidates from /publicMatches with rank tiers 35-65 and an ASCII-name filter, check_player_activity with 4 h < weekly play < 10 h, search loop, per-match download and weekly CSVs, zip, schema preview); Final Project (Dota 2 Performance)/Code/Datasci_Analysis.py and datasci_preprocessing.py (notebook exports with In[] markers, display() calls and a google.colab import)"}
verified: false
---
# Retrieving the Dota 2 data: rate limits, a player search, and selection bias

## What the notebook does

Week 52 lessons 03 and 06 analysed one player's 99 matches. This notebook is where those matches came from. It has four stages:

```text
  1 scan public matches  -->  2 collect candidate players  -->  3 test each player's weekly playtime
                                                                       |
                                                    first player who passes
                                                                       v
                              4 download every match in the window, one CSV per study week
```

The window runs from 2025-11-16 to 2026-02-07, with OpenDota (week 25 lesson 03) as the source.

## Stage 0: a polite API client

`make_request` wraps every call:

- After each successful call it sleeps 1.1 s, which keeps it under about 55 calls per minute.
- On HTTP 429 (Too Many Requests) it sleeps 60 s and tries again.
- On any other status, or a network error, it prints a message and returns `None`.

That is a sound start. Three gaps:

1. **The 429 retry never gives up.** If the API keeps refusing, the loop runs forever. Cap the retries, and double the wait each time (exponential backoff).
2. **No timeout.** `requests.get(url)` without `timeout=` can hang on a dead connection. Use `requests.get(url, params=params, timeout=30)`.
3. **A failed call looks like "no data".** `check_player_activity` treats `None` as "player fails". A network error then silently removes a player from the search. Log failures separately from real rejections.

## Stages 1-3: how the player was chosen

The search walks backwards through `/publicMatches` with `less_than_match_id`. It keeps matches whose average rank tier is 35 to 65 (Crusader 5 to Ancient 5). It opens each match and keeps players who have a public account ID and an ASCII display name. Then it tests each candidate:

> every week in the window, total play time strictly above 4 hours and strictly below 10 hours.

The **first** player who passes becomes the study's subject.

This choice shapes every result:

- **Selection on the outcome.** The paper asks "how consistent is this player's performance over time?" The search kept only a player whose playtime was steady every single week. A player chosen for regular habits is likely to look consistent in other ways too. The study cannot tell us whether consistency is typical.
- **Filters with side effects.** The ASCII-name filter removes players with non-Latin names, which skews the pool by region. The rank filter removes the lowest and highest tiers.
- **n = 1 by design.** Taking the first passing player gives one subject, so no comparison between players is possible.

None of this is wrong for a class project. All of it belongs in the methods section, because the reader cannot guess it. Lesson 02 shows that the paper describes a different selection.

## Stage 4: weeks, two ways

The notebook files matches by **study week**: `(match_date - start_date).days // 7`. The window is 83 days (2025-11-16 00:00 to 2026-02-07 00:00) [ran], so the indices run from 0 to 11: twelve files, week_1 to week_12. The last study week has only 6 days, because the end date is midnight at the start of 7 February.

The analysis later groups by **calendar week** (`to_period('W')`, Monday to Sunday). 16 November 2025 is a Sunday [ran]. So the first calendar week holds only the matches of that one Sunday: week 52 lesson 03 found a "week" with a single match. Twelve study weeks became thirteen calendar weeks. Pick one definition and use it in the code, the tables and the paper.

`datetime.fromtimestamp` also converts to the computer's local time zone. Colab runs in UTC; a laptop in Manila runs at UTC+8. The same match can fall into a different week on each machine. Use `datetime.fromtimestamp(ts, tz=timezone.utc)`.

## What was saved, and what was not

The notebook saves one CSV per week and zips the folder. Good choices: fixed dates, one file per unit, a schema preview cell.

For a reproducible project, also save:

- **The raw JSON** of each match, so later cleaning can be redone without the API. The API's data can change, and older matches can become unavailable.
- **The search log:** how many matches were scanned, how many candidates were tested, and why each failed. This turns "a player was selected" into a method someone else can repeat.
- **Library versions and the run date.**

Two more issues:

- **The player is identified in the saved outputs.** The search finds the account ID, then prints it and the profile URL, and the ID names the output folder and files. The preprocessing notebook shows it about 30 more times. The paper says the player was anonymised. Code handed in with a paper is part of the paper: clear the outputs, or replace the ID with a placeholder before you hand it in.
- **The `.py` exports are not scripts.** `Datasci_Analysis.py` and `datasci_preprocessing.py` are notebook exports. They keep the `In[81]` markers, call `display()` 17 and 8 times, and the preprocessing file imports `google.colab`. Run as `python file.py`, they stop with an error. Move the steps into functions in a real module, or hand in the notebooks.

## Summary

- Rate-limit politely, but cap retries, set a timeout, and separate errors from rejections.
- The player was chosen for steady weekly playtime, then studied for consistency: selection on the outcome. Write the selection into the methods.
- 83 days give 12 study weeks; calendar weeks give 13 groups because the start is a Sunday. Use one definition and UTC.
- Save raw JSON and a search log; keep account IDs out of submitted code and its outputs.
