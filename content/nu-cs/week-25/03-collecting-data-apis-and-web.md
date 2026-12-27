---
id: w25-03-collecting-data-apis-and-web
title: "Collecting data from APIs and web pages without regrets"
week: 25
order: 3
minutes: 40
objectives:
  - keep API keys out of notebooks and repositories
  - estimate how long a download plan takes and respect rate limits with backoff
  - save raw responses and make a sample reproducible
  - weigh a site's terms against official datasets before scraping, and read embedded JSON-LD
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/dota2.ipynb (OpenDota API: hero stats, random match ids, raw JSON files, match filters, player table)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/imdb.ipynb (IMDb Top TV chart, JSON-LD script, poster download, CSV)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_Exercises/finalAnalysis.ipynb and imdbtempanalysis.ipynb (random poster sample, per-title IMDb page requests)"}
verified: false
---
# Collecting data from APIs and web pages without regrets

The course's final project notebooks build their own datasets. One downloads Dota 2 matches from the OpenDota API. The others collect IMDb's top TV shows, their posters and their ratings. Collecting data is where many projects go wrong before any model runs. This lesson goes through the decisions that the notebooks make, well or badly.

## 1. An API key is a password

The Dota notebook writes its OpenDota key into a cell as a plain string. Anyone who sees the notebook, or any commit that ever contained it, can use the key, and the provider bills or blocks the owner. Deleting the line later does not help, because Git keeps the history.

- Read the key from the environment: `api_key = os.environ["OPENDOTA_API_KEY"]`, set outside the notebook, or from a `.env` file that `.gitignore` excludes.
- If a key was ever committed or shared, **revoke it and make a new one**. That is the only real fix.

## 2. Do the arithmetic before you download

The notebook's loop requests 100,000 random match ids with `time.sleep(2)` after each one: at least 200,000 seconds, about **55.6 hours**, before any response time. Random ids can also miss: an id may not exist, may be private, or may fail the filters later. A two-minute calculation would have shown that the plan needs a smaller target or a better source of ids, such as an endpoint that lists recent public matches.

Then respect the service:

- Read its documented rate limit and stay below it.
- Handle **HTTP 429** ("too many requests") by waiting and retrying with **exponential backoff**: wait 1 s, then 2 s, 4 s, and so on, up to a limit. The notebook silently skips every non-200 response, so a rate-limited hour looks like "no data".

## 3. Keep the raw responses

The Dota notebook gets one thing very right: it saves each match as a raw JSON file and builds the table later, in `process_dota_matches`. You can then change filters or features without downloading again. Make it a **cache**: before requesting an id, check whether its file already exists. A crash after 20 hours then costs minutes, not a restart.

The filters are explicit and sensible: at least 10 minutes of play, 10 human players, ranked lobbies only. Write such filters down in the report, because they define the population that your conclusions apply to.

## 4. Make the sample reproducible

The poster notebooks pick a random sample with `random.sample` and no seed (1,000 posters in `finalAnalysis`, 200 in
`imdbtempanalysis`), then fetch each title's IMDb page and **silently drop** every title whose page lacks a rating, a date or a genre. Two problems follow:

- Every run analyses a different sample, so the results cannot be repeated. Sort the file list and pass a seed: `random.Random(42).sample(sorted(all_images), n)`.
- Dropping incomplete titles is a filter that nobody chose on purpose. If newer or less popular shows are more often incomplete, the sample shifts toward older, popular ones. Count the drops and report them.

The analysis functions also fetch every page again on each run. Fetch once, save, analyse many times.

## 5. Scraping: terms first, then code

The IMDb notebooks request pages with a browser's User-Agent string copied in, so the requests look like a person's browser. Before scraping any site:

1. Read its terms of use and its `robots.txt`. Many large sites, IMDb among them, restrict automated collection in their conditions of use.
2. Look for an official route. IMDb publishes downloadable datasets for personal and non-commercial use, which include ratings, vote counts, years and genres. Many sites offer an API.
3. If you still scrape, identify yourself honestly in the User-Agent, go slowly and cache everything.
4. Remember that images such as posters are copyrighted. Analysing them privately is different from republishing them.

## 6. Prefer structured data in the page

When a page must be read, the notebooks use a robust trick: many pages embed their key facts as **JSON-LD**, a `<script type="application/ld+json">` block with machine-readable fields (`name`, `aggregateRating`, `genre`, `datePublished`). Parsing that JSON breaks far less often than picking values out of the visible HTML, whose layout changes often.
