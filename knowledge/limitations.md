# Data limitations

## Anonymisation

Sensor names are anonymised. Mapping `sensor_21` or another field to a physical sensor is not supported.

## Missing production context

The dataset does not contain recipes, process chambers, product identifiers, equipment maintenance history, operator actions, causal labels, or verified physical sensor identities.

## Timestamp semantics

Timestamp labels provide an observation sequence. They do not provide a published wall-clock time or a guaranteed process-step duration.

## Scope

The data covers two equipment units and the published wafer outcomes. It supports exploratory analysis of this sample and cannot represent all production equipment or the full manufacturing chain.

## Interpretation

Rankings describe differences in the available observations. They are candidates for investigation and must not be described as proven root causes.
