# Zeiss Semiconductor Data Agent

A traceable LLM retrieval-augmented generation (RAG) Data Agent for the Zeiss AI Engineer use case. It combines grounded domain knowledge with exact SQL over a public semiconductor manufacturing dataset.

Implementation plan: [plan.md](plan.md)

## What the vertical slice demonstrates

The working prototype accepts questions through a command-line interface, retrieves relevant knowledge, queries the manufacturing data when exact evidence is needed, and returns source-labelled evidence.

| Demo | Question | Verified behavior |
|---|---|---|
| Dataset answer | How many response wafers have no equipment 1 sensor record? | Returns `348`, the SQL, both source files, and the dataset DOI. |
| Context answer | For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes? | Ranks `sensor_21` and `sensor_3` highest, cites the separation definition, and explains that association does not establish causation. |
| Controlled refusal | Which recipe or process chamber caused lot 2, wafer 1 to fail? | Returns `insufficient_evidence` because recipe and chamber fields are absent. |

## Architecture

```mermaid
flowchart LR
    CLI[CLI] --> G[LangGraph workflow]
    G --> R[RAG retrieval]
    R --> E[Ollama embeddings]
    R --> K[(SQLite knowledge index)]
    G --> D[(DuckDB manufacturing data)]
    G --> L[Ollama generation]
    G --> T[(SQLite traces)]
```

### CLI workflow

`python -m zeiss_data_agent` is the only application entry point. The CLI imports
`agent.ask()`, runs the bounded LangGraph workflow in the terminal process, and prints
the resulting answer, evidence, limitations, and trace metadata as JSON.

The request flow is:

1. Classify the question and enrich it for retrieval.
2. Embed the retrieval query with `nomic-embed-text`.
3. Retrieve the highest-scoring chunks from the five versioned knowledge documents.
4. Execute an explicit, validated DuckDB query when the question requires exact data.
5. Ask `granite4.2:3b` to phrase an answer from verified facts and retrieved context.
6. Validate numerical and causal-language requirements; use a deterministic answer if model output fails validation.
7. Unload both local models and return answer, evidence, limitations, and trace metadata, then persist the trace in SQLite.

Ollama model memory is scoped to the run. Each embedding or generation request uses
`keep_alive: 0`, and `ask()` also performs a best-effort unload of the embedding and
generation models in a `finally` block. The Ollama server itself stays running; only the
models are released.

## Architecture documents

- [AI Factory reference architecture](docs/architecture.md)
- [Cloud versus on-premises](docs/cloud-vs-onprem.md)
- [Production readiness](docs/production-readiness.md)
- [Reusable Mermaid architecture source](artifacts/architecture.mmd)
- [Rendered architecture SVG](artifacts/architecture.svg)
- [Rendered architecture PNG](artifacts/architecture.png)

## Design decisions

### Hybrid RAG and structured data access

The task requires both domain context and answers about structured data. Vector retrieval works for KPI definitions, grain, limitations, and evidence policy. Exact counts and sensor aggregates are executed as SQL against DuckDB and supplied to the model as verified facts.

### DuckDB for manufacturing data

DuckDB runs inside the Python process and is designed for joins and analytical aggregation. The prototype joins `response.csv` with equipment sensor observations, unpivots 24 sensor columns, groups values by wafer class, and ranks sensors. The database is generated locally from the verified CSV files.

### SQLite for RAG metadata and traces

SQLite stores 22 heading-level knowledge chunks, their 768-dimensional embeddings, source metadata, and compact ask traces. A separate vector database would add operational cost without improving this small corpus.

### Controlled orchestration

The three demo paths use explicit intent routing and predefined SQL. LangGraph bounds the workflow, while the model is responsible for grounded response phrasing. This keeps the live demo reliable and avoids allowing the model to generate unrestricted SQL. A general validated SQL tool is available for future extensions.

### Evidence and refusal

Every response includes retrieved chunk IDs or executed SQL, source files, dataset DOI, licence, model name, and trace details. Refusal is a required outcome when fields are missing. It is not treated as an application error.

### Data grain correction

`response.csv` contains 2,638 rows but only 1,319 distinct `(lot, wafer)` keys. The 1,319 duplicate rows repeat the same response and class exactly. Wafer-level calculations therefore deduplicate the key first. The missing-equipment-1 query returns 348 only with this correct grain.

## Dataset

[Equipment Sensor Data from Semiconductor Frontend Production](https://zenodo.org/records/4322353)

- DOI: [10.5281/zenodo.4322353](https://doi.org/10.5281/zenodo.4322353)
- Producer: KAI Kompetenzzentrum Automobil- und Industrieelektronik
- Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Downloaded archive: `EquipmentDataFinal.zip`
- Published MD5: `e42942d4cf1771f4e53967d760679c88`
- Verified SHA-256: `71ff55f96058da865f43db7d27df43e5b93d3d682ef13dbf809c034edb658091`

The downloaded files and generated databases are ignored by Git. Dataset metadata is recorded in `data/manifest.json`.

## Setup

### 1. Install prerequisites

```bash
brew install uv python@3.14 ollama
```

### 2. Create and activate the Python environment

```bash
uv venv --python 3.14 --seed .venv
source .venv/bin/activate
uv sync --locked
```

### 3. Install the local models

Run Ollama in its own terminal if the Ollama application is not already serving requests:

```bash
ollama serve
```

In another terminal, pull the tested generation and embedding models:

```bash
ollama pull granite4.2:3b
ollama pull nomic-embed-text
ollama list
```

### 4. Configure the application

The defaults match the tested local setup.

Available settings:

```dotenv
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=granite4.2:3b
OLLAMA_EMBED_MODEL=nomic-embed-text
USE_LLM=true
MAX_TOOL_STEPS=4
MAX_QUERY_ROWS=100
```

### 5. Download and verify the dataset

```bash
uv run python scripts/fetch_data.py
```

The script checks the published MD5 and expected SHA-256, safely extracts the four expected files, and refreshes `data/manifest.json`.

### 6. Build DuckDB

```bash
uv run python scripts/build_database.py --force
```

This verifies the source row counts and creates `data/duckdb/manufacturing.duckdb`.

### 7. Build the RAG index

```bash
uv run python scripts/build_knowledge_index.py --force
```

This chunks `knowledge/*.md`, calls the local Ollama embedding endpoint, and creates `data/rag/knowledge.sqlite3`.

## Run the prototype

### Command-line interface

Run all three required demo paths:

```bash
uv run python -m zeiss_data_agent --demo
```

Run one question:

```bash
uv run python -m zeiss_data_agent \
  "How many response wafers have no equipment 1 sensor record?"
```

### Check the acceptance demos

```bash
uv run python scripts/check_demo.py
```

Expected output:

```text
PASS [answered] How many response wafers have no equipment 1 sensor record?
PASS [answered] For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes?
PASS [insufficient_evidence] Which recipe or process chamber caused lot 2, wafer 1 to fail?
```

## CLI examples

### Dataset-backed question

```bash
uv run python -m zeiss_data_agent \
  "How many response wafers have no equipment 1 sensor record?"
```

Expected answer:

```text
348 response wafers have no equipment 1 sensor record.
```

### Context-heavy question

```bash
uv run python -m zeiss_data_agent \
  "For equipment 1, which sensors differ most between good and bad wafers, and is that enough to call them root causes?"
```

Expected answer includes:

```text
sensor_21, sensor_3, and sensor_8, ranked by separation score.
These sensors are associations for investigation; this dataset does not establish root cause.
```

### Controlled-refusal question

```bash
uv run python -m zeiss_data_agent \
  "Which recipe or process chamber caused lot 2, wafer 1 to fail?"
```

Expected response status:

```json
{
  "status": "insufficient_evidence"
}
```

The refusal reports that recipe, chamber, causal labels, and verified physical sensor identities are absent.

## Response evidence

Each CLI result contains:

- `status`: `answered` or `insufficient_evidence`
- `answer`: model-generated or deterministic grounded text
- `evidence`: retrieved knowledge chunks and executed dataset queries
- `source_files`: source CSVs behind structured evidence
- `sql`: exact SQL used for numerical claims
- `doi` and `licence`: dataset provenance
- `limitations`: interpretation and scope constraints
- `trace`: model, embedding model, intent, latency, chunk IDs, and tool-call count

Execution traces are persisted in `data/rag/traces.sqlite3`.

## Supported questions

The vertical slice reliably routes and validates these paths:

- Equipment 1 coverage gaps calculated from distinct wafer keys.
- Good-versus-bad sensor separation for equipment 1.
- The dataset-specific meaning of `good` and `bad`.
- Refusals for absent recipe or chamber information.
- Explicit refusal for questions outside the supported vertical slice.

Broader natural-language SQL generation is intentionally bounded. It can be added behind stricter authorization, query-policy, and evaluation controls.

## Limitations

- Sensor rankings describe associations in this sample and do not prove root causes.
- Sensor names are anonymised and have no published physical identities.
- The dataset has no recipes, chambers, maintenance history, operator actions, or wall-clock process timestamps.
- The public dataset represents two equipment units and is not real company or confidential data.
- The current local setup uses `granite4.2:3b`; model selection remains configurable.
