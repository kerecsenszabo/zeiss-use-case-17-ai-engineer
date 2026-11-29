# Data model

## Grain

`response.csv` contains 2,638 rows but only 1,319 distinct `(lot, wafer)` test results. The additional rows repeat the test result exactly, so wafer-level calculations must first deduplicate the composite key. Each equipment file has many timestamp observations per wafer; the published description reports 176 timestamp records per wafer.

## Keys and joins

The composite key `(lot, wafer)` joins test responses to equipment observations. A direct join of `response` and an equipment table repeats the response once per timestamp and is valid only when an aggregate is intended.

## Sensor columns

Equipment 1 contains anonymised fields `sensor_1` through `sensor_24`. Equipment 2 contains anonymised fields `sensor_25` through `sensor_56`.

## Timestamps

The `timestamp` column is represented as labels such as `timestamp_0`, `timestamp_1`, and so on. It indicates an observation sequence and does not publish a wall-clock manufacturing time.

## Missing coverage

The wafer keys present in an equipment table need not equal the keys present in `response.csv`. Coverage gaps must be measured with a key-level left anti-join or equivalent query.
