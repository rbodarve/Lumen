---
id: w31-06-collection-scripts-that-lie-quietly
title: "Collection scripts that fail quietly: Dota matches, IMDb episodes and social media posts"
week: 31
order: 6
minutes: 45
objectives:
  - explain why drop_duplicates with inplace=True on a temporary DataFrame does nothing
  - write a paging loop that stops when the API returns a stale or empty page
  - list the ways a regex-on-HTML scraper breaks, and what to keep when reusing someone else's notebook
  - decide what a social media scraper may collect, and when it should not run at all
sources:
  - {id: nu-ccadmacl, scope: "Scratch Code/DotA2_OpenDotaExtraction.ipynb (API key cell, extractMatchInfo, publicMatches paging with less_than_match_id, drop_duplicates and rename, heroes and heroStats downloads)"}
  - {id: nu-ccadmacl, scope: "Scratch Code/00.scrape-imdb-ratings.ipynb (regular expressions for the top chart, get_ratings per season, get_all_ratings with the repeated-season stop, convert2df)"}
  - {id: nu-ccadmacl, scope: "Scratch Code/facebook-scraping-notebook.ipynb (scrape_facebook_pages with get_posts, the fields collected, delay between pages)"}
verified: false
---
# Collection scripts that fail quietly: Dota matches, IMDb episodes and social media posts

The scratch-code folder holds three data-collection notebooks that did not make it into the paper: a Dota 2 match downloader, an IMDb episode-ratings scraper and a Facebook post scraper. Weeks 25 and 26 covered the project's own scrapers and the habit of failing loudly. These three add new failure modes: a line that looks like it removes duplicates and does not, a loop that fails late and takes all its data with it, markup-dependent regular expressions, and a question that is not technical at all.

## The Dota downloader

The notebook asks OpenDota's public-matches endpoint for 100 recent matches, then pages backwards 300 times with `less_than_match_id`, each time using the smallest match id seen so far as the cursor. (Its first cell again holds an API key in plain text; week 25 covered why that key must be revoked and moved to an environment variable. The key is not even used by the `curl` calls that follow.)

### A deduplication that does nothing

After the loop, the notebook runs:

`pd.DataFrame(df).drop_duplicates(subset=[0], inplace=True, keep='last')`

`pd.DataFrame(df)` builds a new, temporary DataFrame. `inplace=True` removes the duplicates from that temporary object, which is thrown away at the end of the line. The next line builds a fresh DataFrame from the original list, with every duplicate still there. `inplace=True` modifies the object it is called on; it cannot reach back into the list the object came from. The fix is to assign: `df = pd.DataFrame(df).drop_duplicates(subset=[0], keep="last")`.

### A loop that fails late and loses everything

Each round runs `curl ... > publicMatches.json` through `os.system` and then reads the file. Four things can go wrong, and the code checks none of them:

1. **curl fails** (no network, curl missing). The shell opens the file for writing before curl starts, so the file is emptied first. A failed curl leaves an empty file, in bash and in Windows `cmd` alike, and `json.load` raises an error. That failure is loud, but it comes late: every match collected so far exists only in the list `df`, which is saved after the loop. A failure in round 250 loses the 249 rounds before it.
2. **The API rate-limits the request.** The response is an error object instead of a list. Iterating over a dictionary yields its keys, so `extractMatchInfo` receives a string and crashes, with the same loss.
3. **A page comes back empty.** The cursor does not move, and every remaining round repeats the same useless request.
4. **No delay between requests.** 300 rapid requests are exactly what rate limits exist to stop.

The deduplication bug does no harm in this run only because pages fetched with `less_than_match_id` do not overlap; the first change that lets them overlap would expose it. Use `requests` with a timeout, check the status code and the type of the response, sleep between calls, stop when a page is empty or the cursor fails to move, and save each page as it arrives.

Two smaller points: a comment says the code looks for game mode 2, but no line filters on it; and `datetime.fromtimestamp` converts start times to the local time zone of whichever machine runs the notebook.

## The IMDb episode scraper

This notebook is not the authors' own: its first cell is an "Open in Colab" badge pointing to a public repository by another developer. Reusing open code is normal; keep the link and check the repository's licence, and say in the paper which code you reused.

It scrapes with regular expressions over HTML strings, for example `'">(.*)</a>'` for a title. Three weaknesses:

- **Greedy patterns.** `(.*)` matches as much as possible, so if the snippet contains a second `</a>`, the title swallows everything up to the last one. `(.*?)`, or better an HTML parser's text extraction, avoids that.
- **Markup dependence.** The patterns rely on class names such as `titleColumn` and `ipl-rating-star`. When the site redesigns its pages, `re.search` returns None and `.group(1)` raises an error, or `findAll` returns an empty list and the code records zero episodes without complaint.
- **Episode numbers by position.** `convert2df` numbers episodes 1, 2, 3 by their order in the list of ratings found. An episode without a rating is skipped, so every later episode gets the wrong number.

The stop rule is clever: when asked for a season past the last one, the site shows the last season again, so the loop stops when a season's ratings repeat the previous season's. It would also stop early if two real seasons had identical rating lists; unlikely, but a check on season count from the show page would be safer.

## The Facebook scraper

The third notebook uses a third-party library to collect posts from public pages: text, time, location, likes, comments, shares and links. Two technical slips first: the argument named `posts_per_page` is passed as the library's `pages` parameter, which counts result pages, not posts; and the two-second delay runs once per Facebook page scraped, not between the many requests `get_posts` makes for one page. A third slip makes failures quiet: `except Exception` prints a message and moves on, so a page that fails simply has no posts in the table.

The larger issues are not technical:

- **Platform terms.** Major social media platforms forbid automated collection without permission in their terms of service. Their official research access programmes exist for that purpose.
- **Personal data.** Post text and location can identify people, including people named or tagged in a post, not just page owners. (The `comments` field is a count, so commenters themselves are not collected.) Privacy laws such as the Philippines' Data Privacy Act of 2012 apply to collecting and storing such data, and a university project would need ethics review.
- **Need.** None of the paper's questions about TV posters requires social media posts. Data you do not need is data you should not collect.

A short rule for any scraper: check the terms, collect only the fields the question needs, avoid personal data or get approval for it, rate-limit, and store what you collected with the date and the code version.

```python
import pandas as pd

rows = [[101, "a"], [102, "b"], [101, "a"]]
pd.DataFrame(rows).drop_duplicates(subset=[0], inplace=True)   # changes a temporary, then discards it
df = pd.DataFrame(rows)
print(len(df))                                                 # 3: the duplicate is still there

df = pd.DataFrame(rows).drop_duplicates(subset=[0], keep="last")
print(len(df))                                                 # 2
```
