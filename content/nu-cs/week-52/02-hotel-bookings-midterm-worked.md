---
id: w52-02-hotel-bookings-midterm-worked
title: "The hotel-bookings midterm worked: distributions, groups and rates"
week: 52
order: 2
minutes: 45
objectives:
  - read describe() and skew() output to find skew and outliers, and pick a plot that shows them
  - compare two groups with medians and a box plot, not only with means
  - order calendar months correctly before a seasonal comparison
  - compute a real rate (a share of bookings) and tell it apart from a difference of counts
sources:
  - {id: nu-ccdatscl, scope: "Drive Export notebooks/CCDATSCL_EXAM.ipynb (rubric: 8/6/6 points per question; variable definitions of the Kaggle hotel-booking-demand data; questions 1-5 with the saved outputs: describe and skew of lead_time and adr, lead time by is_canceled, ADR pivot by month and hotel, repeated-guest pivots, correlations with is_canceled)"}
verified: false
---
# The hotel-bookings midterm worked: distributions, groups and rates

## The exam

The midterm uses the hotel-booking-demand data from Kaggle: 119,390 bookings at a resort hotel and a city hotel, with 32 columns. There are five questions of 20 points each. The rubric splits each question into analysis (8), visuals (6) and interpretation (6). So a correct number with no plot, or a plot with no stated conclusion, loses a third of the marks.

All numbers below come from the notebook's saved outputs. The data file is not stored in Lumen, so the lesson does not rerun them.

## Q1: the shape of lead_time and adr

The saved `describe()` output:

| | lead_time (days) | adr (per night) |
|---|---|---|
| mean | 104.0 | 101.8 |
| 25% | 18 | 69.29 |
| median | 69 | 94.58 |
| 75% | 160 | 126.0 |
| max | 737 | 5400 |
| min | 0 | −6.38 |
| skew | 1.35 | 10.53 |

How to read it:

- **lead_time is right-skewed.** The mean (104) is well above the median (69). Half the bookings are made more than 69 days ahead. A quarter are made more than 160 days ahead. So "most guests book on the same day" is false: the 25th percentile is already 18 days.
- **adr has a large skew from a few rows.** The quartiles are close together (69 to 126), so the bulk is not very skewed. One booking at 5400 and a negative rate (−6.38) produce the skew of 10.5. These rows need a look before any mean of adr is trusted.
- **The plot type matters.** `df['adr'].plot()` draws a line through the values in row order. Row order means nothing here, so the line shows nothing. Use a histogram or a box plot. For a long right tail, a histogram on a log scale, or one clipped at the 99th percentile, shows the bulk and the tail.

A median and a pair of quartiles describe a skewed variable better than a mean and a standard deviation.

## Q2: lead time and cancellation

The saved group means: canceled bookings 144.8 days, kept bookings 80.0 days. Canceled bookings are made 1.8 times further ahead on average [ran].

The direction is right, but a full answer adds three things:

1. **Medians per group,** `df.groupby('is_canceled')['lead_time'].median()`, because the variable is skewed.
2. **A box plot,** `df.boxplot(column='lead_time', by='is_canceled')`. The rubric asks for at least one visual.
3. **The rate by lead-time band,** which answers "do longer lead times cancel more often" directly:

```python
bands = pd.cut(df['lead_time'], [0, 7, 30, 90, 180, 800], right=False)
df.groupby(bands, observed=True)['is_canceled'].mean()
```

The exam's instructions ask how lead time differs between canceled and kept bookings, so the group means do what was asked. The headline question, though, is about the cancellation rate as lead time grows, and the rate by band answers it directly. Both views agree here; give both.

## Q3: seasonality and months in the wrong order

The pivot by `arrival_date_month` sorts the months alphabetically: April, August, December, February, and so on. A line plot of that order shows a zig-zag that is not a season. Fix the order first:

```python
months = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
df['arrival_date_month'] = pd.Categorical(df['arrival_date_month'], months, ordered=True)
df.pivot_table(index='arrival_date_month', columns='hotel', values='adr',
               aggfunc='mean', observed=True).plot(marker='o')
```

The saved numbers show the pattern even in alphabetical order. In August the resort hotel's mean rate is 186.8 and the city hotel's 114.7: the resort charges 1.63 times as much. In January the resort charges 49.5 and the city hotel 82.6: 0.60 times as much [ran]. The full table shows two different seasons:

- **The resort** peaks sharply in July and August. These are the only two months in which it charges more than the city hotel.
- **The city hotel** is flatter, from 82.6 in January to its peak of 121.6 in May. In May it charges 42.9 more than the resort.

So "both hotels spike from June to August" is only half right. The city hotel's prices are high from April to September, with no summer spike.

The `sum` of adr in the same pivot is not a price. It grows with the number of bookings, so it mixes demand with price. Leave it out, or say what it measures.

## Q4: repeated guests and a rate that is not a rate

Repeated guests are a small group: 2,032 + 1,778 = 3,810 bookings, 3.19% of all bookings [ran].

The answer used `max` of booking_changes and lead_time per group. A maximum is one extreme booking, not group behaviour. Use the mean or the median.

The answer then made a column `previous_cancellations − previous_bookings_not_canceled` and called it a cancellation rate. Its values run from −66 to 26. A rate lies between 0 and 1. Two better choices:

- the **current** cancellation rate per group: `df.groupby('is_repeated_guest')['is_canceled'].mean()`. This is what the question asks.
- the **past** cancellation share per guest: `previous_cancellations / (previous_cancellations + previous_bookings_not_canceled)`, defined only when the denominator is above 0. First-time guests have no history, so their share is undefined, not 0.

The negative mean (−4.09) for repeated city guests only says that repeated guests have many past bookings.

## Q5: correlation with a 0/1 outcome

The saved correlations with `is_canceled`: lead_time 0.293, booking_changes −0.144, days_in_waiting_list 0.054.

- A Pearson correlation between a 0/1 variable and a number is the point-biserial correlation. It is valid, but it only measures a straight-line relation.
- The question asks how **three** variables interact. Three separate correlations do not show an interaction. A table does: the cancellation rate by deposit type and lead-time band, for each hotel.

```python
df.pivot_table(index=bands, columns='deposit_type', values='is_canceled', aggfunc='mean', observed=True)
```

- Watch for leakage. `reservation_status` is "Canceled" exactly when `is_canceled` is 1. It is the outcome under another name, so it cannot explain cancellations.

## Summary

- Skewed data: report the median and quartiles; plot a histogram or a box plot, never a line over row order.
- Answer the question as asked: "do long lead times cancel more?" needs the rate per lead-time band.
- Put months in calendar order with an ordered Categorical before plotting a season.
- A rate is a share between 0 and 1. A difference of two counts is not a rate.
- An interaction needs a cross-table of several variables, not separate correlations.
