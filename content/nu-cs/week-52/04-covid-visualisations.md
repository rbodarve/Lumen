---
id: w52-04-covid-visualisations
title: "Exercise 4 worked: plotting cumulative COVID-19 counts honestly"
week: 52
order: 4
minutes: 40
objectives:
  - turn cumulative counts into daily new cases per country, and smooth them with a 7-day mean
  - choose between a linear and a log axis when countries differ in size
  - sum province rows before comparing countries, and pick one snapshot date
  - size map bubbles by area and keep one size scale across related charts
sources:
  - {id: nu-ccdatscl, scope: "Drive Export notebooks/Exercise4.ipynb (Kaggle corona-virus-report, covid_19_clean_complete; df.info: 49,068 rows, 10 columns, Province/State 14,664 non-null; Philippines rows; tasks 1-7 with the worked code: global line, three countries, active vs recovered, top 10 bar, WHO region bar, lat/long bubble map, Europe bubble map); Drive Export notebooks/Exercise4_Draft.ipynb (the same tasks with empty answer cells)"}
verified: false
---
# Exercise 4 worked: plotting cumulative COVID-19 counts honestly

## The data

Exercise 4 uses a Kaggle copy of the Johns Hopkins COVID-19 counts. The saved `df.info()` shows 49,068 rows and 10 columns: Province/State, Country/Region, Lat, Long, Date, Confirmed, Deaths, Recovered, Active and WHO Region.

The dates run from 2020-01-22 to 2020-07-27: 188 days. 49,068 / 188 = 261 locations per day [ran]. A location is a country, or a province of a country such as China or Canada. Only 14,664 rows have a province, so most countries have one row per day.

The draft notebook holds the empty template. The worked notebook answers all seven tasks. Its code is correct pandas. The lessons are about what the charts claim.

## Three facts about the columns

1. **Confirmed, Deaths and Recovered are cumulative.** Each value is the total so far. A cumulative line can only rise or stay flat, so it always "looks bad", and it hides when the spread slowed.
2. **Active is derived:** Active = Confirmed − Deaths − Recovered. The Philippine row for 2020-07-23 checks out: 74,390 − 1,871 − 24,383 = 48,136 [ran]. So Active is only as good as Recovered. Countries reported recoveries late, irregularly or not at all, and then Active grows even when people have recovered.
3. **Country totals need a sum.** A country with provinces has several rows per date. The worked code groups by Date and Country/Region before plotting, which is right.

## Tasks 1-3: lines over time

The worked notebook plots cumulative Confirmed for the world and for the Philippines, China and Italy. Both charts are correct. They answer "how many cases so far". The question people usually ask is "is it getting better or worse", and that needs **daily new cases**:

```python
by_country = df.groupby(['Country/Region', 'Date'])['Confirmed'].sum()
new = by_country.groupby(level=0).diff()          # per country: today minus yesterday
smooth = new.groupby(level=0).transform(lambda s: s.rolling(7).mean())
```

- `diff` must run **within** each country. A plain `diff` over the whole column would subtract one country's last day from the next country's first day.
- The 7-day mean removes the weekly reporting rhythm (fewer reports at weekends).
- Some daily values come out negative, when a country corrected its total down. Keep them visible or note them. Do not clip them silently.

**Linear or log axis?** On a linear axis the largest country flattens the others into the floor. On a log axis, equal slopes mean equal growth rates, so a small country growing fast looks as steep as a large one. Use `plt.yscale('log')` when you compare growth across countries of very different size. Say so in the axis label.

Task 3 plots Active and Recovered for the Philippines. Add a sentence that Active depends on reported recoveries. A sudden drop in Active often means a batch of recoveries was reported on one day.

## Tasks 4-5: bars on one date

The worked code takes the latest date and sums per country (task 4) and per WHO region (task 5). Using one date is required, because summing cumulative values over many dates counts the same cases again every day.

Improvements:

- **Horizontal bars,** sorted, for long country names: `top10.sort_values().plot.barh()`. They read better than rotated labels.
- **Absolute counts favour large countries.** The top 10 by confirmed cases is mostly a list of large, well-tested countries. Cases per 100,000 people needs a population column, which this file does not have. Then say what the chart does and does not show.
- **Testing differs.** A count of confirmed cases depends on how much a country tested. Compare like with like, or warn the reader.

## Tasks 6-7: bubble maps

The worked code plots Long on x and Lat on y, with marker size `s = Confirmed / 2000`. In matplotlib, `s` is the marker's **area** in points squared. So area grows in proportion to the count, which is the right rule: readers judge a bubble by its area. Scaling the radius by the count would make a country with 4 times the cases look 16 times as large.

Three improvements:

1. **Add a size legend.** Without it, nobody can read a bubble as a number. Plot three dummy points (for example 10,000, 100,000 and 1,000,000 cases) with labels.
2. **Keep one scale.** Task 6 divides by 2000 and task 7 by 500. The same country gets a bubble four times larger in the Europe chart. If readers compare the two charts, use the same divisor, or say that the scales differ.
3. **Give the map context.** Points on bare lat/long axes are hard to place. A basemap library (cartopy or geopandas) adds coastlines. Without one, country labels help, as task 7 does.

Task 7 labels only countries above the region's **mean**. Case counts are right-skewed, so few countries pass the mean, and the chart stays readable. That is a sensible rule; state it in the caption.

## Summary

- Cumulative counts only rise. Plot daily new cases with `groupby(...).diff()` within each country and a 7-day rolling mean.
- Use a log axis to compare growth across countries of very different size.
- Active = Confirmed − Deaths − Recovered, so poor recovery reporting inflates it.
- Bars: one date, sum provinces, sort, and note that absolute counts favour large countries.
- Bubbles: area proportional to the value, a size legend, and one scale across related charts.
