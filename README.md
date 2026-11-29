# Zeiss Semiconductor Data Agent

A small, traceable data agent for the Zeiss AI Engineer use case. It combines domain knowledge with exact SQL queries over a public semiconductor manufacturing dataset.

The prototype shows how an AI agent can answer questions with evidence, explain its limitations and refuse when the required data is missing.

Implementation details: [plan.md](plan.md)

## What it does

The command-line agent:

1. receives a question;
2. finds relevant KPI, data-model and evidence-policy documents;
3. queries manufacturing data when an exact answer is needed;
4. uses a local language model to phrase a verified draft;
5. checks the answer and returns its evidence and trace.

The model explains the answer. Separate tools retrieve the rules and calculate the facts.

## Demo questions

| Case | Question | Expected result |
|---|---|---|
| Data | How many response wafers have no equipment 1 sensor record? | `348` missing wafers |
| Context | For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes? | `sensor_21`, `sensor_3` and `sensor_8` are candidates; association does not prove causation |
| Refusal | Which recipe or process chamber caused lot 2, wafer 1 to fail? | `insufficient_evidence` because those fields are absent |

A KPI question such as “What does bad mean in this dataset?” is also supported. It returns the dataset-specific threshold of `response > 0.75`.

## How it works

```text
CLI question
  → LangGraph workflow
      → retrieve knowledge from SQLite RAG
      → run an approved DuckDB query
  → verified draft answer
  → optional Ollama rephrasing
  → answer validation and fallback
  → evidence, limitations and trace
```

The agent uses small, predefined workflows for reliability. Database access is read-only and query results are limited.

## Repository guide

- `src/zeiss_data_agent/`: agent, retrieval, data tools and tracing
- `knowledge/`: KPI definitions, data model, evidence policy and limitations
- `scripts/`: dataset, database and RAG-index build scripts
- `docs/`: architecture, cloud comparison and production readiness

Further reading:

- [AI Factory architecture](docs/architecture.md)
- [Cloud versus on-premises](docs/cloud-vs-onprem.md)
- [Production readiness](docs/production-readiness.md)
- [Architecture diagram](artifacts/architecture.svg)

## Dataset

[Equipment Sensor Data from Semiconductor Frontend Production](https://zenodo.org/records/4322353)

- DOI: `10.5281/zenodo.4322353`
- Producer: KAI Kompetenzzentrum Automobil- und Industrieelektronik
- Licence: CC BY 4.0
- Source files: `response.csv`, `equipment1.csv`, `equipment2.csv`
- Metadata and checksums: `data/manifest.json`

The source data and generated databases are ignored by Git.

## Setup

### 1. Install prerequisites

```bash
brew install uv python@3.14 ollama
```

### 2. Create the Python environment

```bash
uv venv --python 3.14 --seed .venv
source .venv/bin/activate
uv sync --locked
```

### 3. Install the local models

Start Ollama in one terminal:

```bash
ollama serve
```

Pull the tested models in another terminal:

```bash
ollama pull granite4.2:3b
ollama pull nomic-embed-text
```

The application uses these models by default. Create a `.env` file only when the settings need to change.

### 4. Build the data and knowledge index

```bash
uv run python scripts/fetch_data.py
uv run python scripts/build_database.py --force
uv run python scripts/build_knowledge_index.py --force
```

This downloads and verifies the public dataset, creates `data/duckdb/manufacturing.duckdb`, and builds `data/rag/knowledge.sqlite3`.

## Run the agent

Run all three demo questions:

```bash
uv run python -m zeiss_data_agent --demo
```

Run one question:

```bash
uv run python -m zeiss_data_agent \
  "How many response wafers have no equipment 1 sensor record?"
```

Check the demo paths:

```bash
uv run python scripts/check_demo.py
```

Expected output:

```text
PASS [answered] How many response wafers have no equipment 1 sensor record?
PASS [answered] For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes?
PASS [insufficient_evidence] Which recipe or process chamber caused lot 2, wafer 1 to fail?
```

## Response contents

Each result includes:

- `status`: answered or insufficient evidence
- `answer`: the final explanation
- `evidence`: retrieved knowledge and executed data queries
- `limitations`: what the answer cannot establish
- `trace`: model, intent, sources, latency and tool use

Execution traces are stored in `data/rag/traces.sqlite3`.

## Supported questions

The demo reliably handles:

- equipment 1 wafer coverage;
- good-versus-bad sensor comparison for equipment 1;
- the dataset-specific definition of good and bad;
- refusals for missing recipe or chamber data;
- unsupported questions outside the implemented workflow.

## Limitations

- Sensor differences show associations and do not prove root causes.
- Sensor names are anonymised.
- The dataset has no recipes, chambers, maintenance history or causal labels.
- The data describes two equipment units and is not real company data.
- The prototype supports a small set of predefined workflows.
