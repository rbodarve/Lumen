---
id: w26-02-cleaning-a-scraped-poster-table
title: "Cleaning a scraped poster table without losing rows"
week: 26
order: 2
minutes: 50
objectives:
  - predict how pandas duplicated, drop_duplicates and isin treat missing values
  - keep a check and the action that follows it on the same normalised key
  - clean data into a new file and log row counts at each step
  - write an except block that cannot fail on a name that was never assigned
sources:
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/duplicate_checker.ipynb (CSV dupes on Slug and on a case-insensitive Poster copy, dropDupes and dropMissing flags, image dupes, Check Missing Posters)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/episode_poster_modifier.ipynb (snake_case on the Poster column, Slug dedupe, save to a modified_ path)"}
  - {id: nu-ccadmacl, scope: "CCADMACL_COM221_FINAL/missing_posters_retriever.ipynb (download_image per slug, loop over itertuples with positional fields)"}
verified: false
---
# Cleaning a scraped poster table without losing rows

The final project scraped about 60 000 TV shows and about 100 000 posters from IMDb. Three short notebooks then cleaned the table: find duplicates, find posters with no image file, and download the missing ones. Each notebook works on the happy path. Each also has a way to lose rows without telling you. This lesson is about those ways.

## 1. Missing values are equal to each other in duplicate checks

`Series.duplicated()` and `drop_duplicates()` treat all NaN values as one value. In a column where many rows have no poster, every NaN after the first counts as a duplicate.

The checker counts poster duplicates correctly: it calls `dropna` first. But the action that follows does not. With `dropDupes = True`, it runs:

```python
df.drop_duplicates(subset=["Poster"], inplace=True)
```

That keeps **one** row without a poster and deletes all the others. On a toy column `["a.jpg", NaN, NaN, "A.JPG", NaN]`, `duplicated().sum()` is 2 and only 3 rows survive [ran].

## 2. Check and act on the same key

The checker looks for duplicates in an upper-case copy of the poster path, `Poster - CI`. Then the drop runs on the original `Poster` column. So `a.jpg` and `A.JPG` are reported as duplicates and then both kept. The check and the action must use the same key.

The image check has the same mismatch in the other direction. It builds paths as `f"{dir}\\{file}"`, with a Windows backslash, and compares them with `isin` to the `Poster` column. If any row stores a forward slash, it never matches and is reported as missing. Normalise both sides with one function before you compare:

```python
from pathlib import PureWindowsPath

def key(p):
    return PureWindowsPath(p).name.casefold()
```

Also note that on Windows the file system ignores case: two files `A.jpg` and `a.jpg` cannot exist in one folder. So the case-insensitive image duplicate check on Windows can only ever report 0.

## 3. isin is False for missing values

`~df["Poster"].isin(files)` is True for every NaN poster, because NaN is never in the list. So "missing posters" mixes two different groups: rows whose image file is gone, and rows that never had a poster. With `dropMissing = True` (the default in the notebook), both groups are deleted from the CSV.

The notebook then splits `missingPosters` into "missing values" and "no posters". But with `dropMissing = True`, it computes that split on a table it re-filtered *after* the drop, so both views are empty. The useful split had to happen before the drop.

## 4. Clean into a new file, and count

Both flags write back to the only copy of the table: `df.to_csv(targetCSV, index=False)`. Run the cell twice, or change the order of cells, and the input is different from what the notes say. A safer pattern:

1. Keep the scraped file read-only.
2. Write each cleaning result to a new file, for example `episodes_clean.csv`.
3. Print the row count before and after each step, with the reason.

```python
n0 = len(df)
df = df[df["Poster"].notna()]
print(f"dropped {n0 - len(df)} rows with no poster")
```

The poster modifier tries to write a new file, but builds its name as `f"modified_{targetCSV}"`. With `targetCSV = "CSV/imdb_episodes.csv"` that gives `modified_CSV/imdb_episodes.csv`, a folder that does not exist. Use `Path(targetCSV).with_name("modified_" + Path(targetCSV).name)`.

The modifier also changes spaces in the `Poster` column to underscores. It does not rename the image files. If any file name had a space, the table and the folder no longer agree. Change data and files together, or not at all.

## 5. An except block that crashes

The retriever's error handler prints `image_url`:

```python
except Exception as e:
    print(f"Error downloading image for {whereToSave} ({image_url}): {e}")
```

If the page request fails before `image_url` is assigned, this line raises `UnboundLocalError`. The real error is lost, and the loop stops. Set `image_url = None` before the `try`. Then the handler can always run.

The loop also reads fields by position: `entry[1]` and `entry[9]` from `itertuples()`. Position 0 is the index, so these numbers depend on the exact column order of `missing_posters.csv`. Use names instead: `for row in df.itertuples(index=False): row.Slug, row.Poster`.
