# Evidence policy

## Grounding

Numerical claims must be calculated by a deterministic data query. Definitions and limitations must cite a retrieved knowledge chunk.

## Association and causation

A difference between good and bad sensors is an association for investigation. It does not establish that a sensor, equipment condition, recipe, or process chamber caused a wafer failure. Causal language requires data and evidence that this dataset does not provide.

## Refusal

Return `insufficient_evidence` when the question requires a field, process, or external fact that is absent from the available dataset and knowledge. State the missing information rather than inventing it.

## Traceability

Each answer must expose the dataset identifier, source files, SQL used for structured evidence, DOI, model name, retrieved knowledge sources, and relevant limitations.
