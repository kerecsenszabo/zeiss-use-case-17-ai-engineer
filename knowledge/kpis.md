# KPI definitions

## Wafer response and class

A wafer's `response` is the numerical test value supplied in `response.csv`. The supplied `class` column marks `response > 0.75` as `bad` and `response <= 0.75` as `good`.

This threshold is the convention used by this dataset. It is not a universal semiconductor-industry definition.

## Class counts

The source contains 2,638 response rows and 1,319 distinct wafer keys: 1,055 good and 264 bad. Repeated source rows are exact duplicates, so wafer-level counts must deduplicate `(lot, wafer)` before joining equipment observations.

## Equipment 1 coverage

Coverage is the number of response wafers whose `(lot, wafer)` key is absent from equipment 1. Calculate it as a key-level anti-join and do not multiply the count by the 176 sensor timestamps.

## Sensor separation score

For exploratory comparison, aggregate observations by wafer class and sensor. Rank equipment 1 sensors using:

`ABS(bad_mean - good_mean) / GREATEST(ABS(good_mean), ABS(bad_mean), 1e-12)`

The score measures separation between class means in this sample. It does not identify a root cause, process mechanism, or physical sensor.
