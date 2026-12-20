---
id: w26-03-scrapers-that-fail-loudly
title: "Scrapers that fail loudly: columns, threads and quoting"
week: 26
order: 3
minutes: 50
objectives:
  - find a header and row length mismatch, and prevent it with csv.DictWriter
  - explain why NumPy functions such as np.append return a new array instead of changing their input
  - collect results and errors from a thread pool and write the output from one place
  - produce correct CSV text with the csv module instead of hand-made quoting
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/imdb.ipynb (save_episode with JSON-LD, CSV header and appended rows, rate-limit check, title.episode.tsv slugs, np.append, ThreadPoolExecutor with 7 workers)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/imdb_individual_getter.ipynb (one slug, a CSV line built with an f-string and HTML entities)"}
verified: false
---
# Scrapers that fail loudly: columns, threads and quoting

Week 25 covered the rules for collecting data: terms of use, rate limits, raw responses and reproducible samples. This lesson looks at the final project's scraper as code. It runs 7 threads over tens of thousands of pages, and four of its bugs change the data without raising any error.

## 1. Seven column names, six values

`save_episode` writes this header once:

```text
Slug, Title, Rating, Rating Count, Date, Genres, Poster
```

Each row then writes six values: slug, name, rating, date, genres and the poster path. There is no rating count. CSV has no idea which value belongs to which name, so every value after `Rating` moves one column to the left. When pandas reads a toy file built this way, `Rating Count` holds the date, `Date` holds the genre list, `Genres` holds the poster path, and `Poster` is NaN [ran].

Later notebooks read `row["Date"]` and `row["Genres"]`. If they read a file written by this exact version, they get the wrong fields. A data check would have found it at once: `df["Poster"].isna().mean()` would be 1.0.

The robust fix is to name every value when you write it:

```python
import csv

FIELDS = ["Slug", "Title", "Rating", "Date", "Genres", "Poster"]

with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writerow({"Slug": slug, "Title": name, "Rating": rating,
                "Date": date, "Genres": genres, "Poster": poster})
```

`DictWriter` raises `ValueError` for a key that is not in `FIELDS`, and it writes an empty cell for a missing key. The columns can no longer move.

## 2. A result that is thrown away

```python
episodeSlugs = imdbItems["parentTconst"]
np.append(episodeSlugs, imdbItems["tconst"])
```

`np.append` does not change its input. It returns a new array, and here that array is discarded [ran]. NumPy arrays have a fixed size, so most NumPy functions work this way. So only the parent (series) ids are scraped.

By luck, that is what the project needed: the `tconst` column holds episode ids, and `save_episode` skips anything that is not a `TVSeries`. Adding them would have meant millions of extra page requests, all of them skipped. Still, write the intent in code: `slugs = imdbItems["parentTconst"].unique()`.

## 3. Seven threads, one file

The slugs are split into 7 chunks, and each chunk runs in its own thread. Every thread opens the same CSV in append mode and writes to it. Three problems follow:

- **The header race.** Each thread checks `os.path.exists(csv_name)` and writes the header if the file is missing. Two threads can both see "missing" at the start and both write a header.
- **Mixed lines.** The threads write to one file with no lock. Short rows usually come out whole, but nothing guarantees it.
- **Lost errors.** `pool.submit(...)` returns a future, and the notebook never looks at it. Any error that escapes a thread is silently stored in that future and never seen. Inside `save_episode`, a broad `except` also turns every failure into one printed line among thousands.

The rate-limit check runs only once, before the threads start. If IMDb starts refusing requests later, the threads carry on and record failures.

A cleaner design keeps the threads for the slow part (network requests) and does all writing in one place:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as pool:
    for slug, result in zip(slugs, pool.map(safe_fetch, slugs)):
        ...  # the main thread writes rows and records errors
```

`safe_fetch` returns either a row or an error message, and never raises. The main thread then writes each row and counts each error. At the end you know exactly how many slugs failed and why.

## 4. CSV is not HTML

`imdb_individual_getter.ipynb` prints one CSV line by hand. It escapes the description with HTML entities such as `&amp;` and `&quot;` (and then never prints it), and it puts quotes around the genre list only when that list has a comma. The title is printed as it is.

CSV quoting has different rules. A field that contains a comma, a quote or a line break must be enclosed in double quotes, and every quote inside it is doubled. HTML entities do nothing for CSV; they would only stay in the data as literal text. A title like `Love, Death & Robots` is printed without quotes, so its comma splits it into two columns. Let the `csv` module do it:

```python
import csv, io

buf = io.StringIO()
csv.writer(buf).writerow([slug, name, rating, date, genres, poster])
line = buf.getvalue()
```

One more detail: the line uses `f"{re.sub(r"\s+", "_", name)}"`, with double quotes inside a double-quoted f-string. That is valid only from Python 3.12 (PEP 701). On 3.11 or earlier, the cell is a syntax error. If a notebook depends on a recent Python feature, write the required version at the top.
