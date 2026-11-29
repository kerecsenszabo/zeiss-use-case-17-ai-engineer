# AI Factory reference architecture

## Decision

Use an **on-premises/private-cloud primary operating model** for the production data plane. Provide a shared AI Factory control plane that can run inside the corporate network or, where policy permits, in an approved cloud region.

The architecture separates three concerns:

1. **Control plane:** how agents are developed, approved, versioned, evaluated, deployed, and observed.
2. **Runtime:** how an approved agent executes bounded model, retrieval, and tool steps.
3. **Protected data plane:** where manufacturing data, domain knowledge, evidence, and traces remain.

This separation lets teams reuse one operating model across multiple data agents while keeping sensitive factory data and tool execution close to its source.

## Architecture diagram

The reusable Mermaid source is [artifacts/architecture.mmd](../artifacts/architecture.mmd). Rendered artifacts are available as [SVG](../artifacts/architecture.svg) and [PNG](../artifacts/architecture.png).

![AI Factory architecture](../artifacts/architecture.svg)

```mermaid
flowchart LR
    U[Business user] --> CLI[CLI]

    subgraph CONTROL["AI Factory control plane"]
        GOV[Policy, identity<br/>and approvals]
        REG[Agent, prompt and<br/>tool registry]
        DEV[Development<br/>templates]
        EVAL[Evaluation and<br/>regression suite]
        OBS[Logs, traces, metrics<br/>alerts and feedback]
    end

    subgraph RUNTIME["Approved on-premises runtime"]
        ORCH[LangGraph orchestrator<br/>bounded steps]
        GUARD[Input/output and<br/>evidence guardrails]
        MODEL[Ollama model gateway<br/>local or approved endpoint]
        VERIFY[Numerical and citation<br/>verifier]
    end

    subgraph DATA["Protected manufacturing data plane"]
        CATALOG[Data catalogue and<br/>semantic metadata]
        SQL[DuckDB<br/>read-only structured data]
        RAG[RAG retrieval<br/>SQLite vector index]
        KB[KPI, schema, evidence<br/>and limitation records]
        TRACE[Trace store<br/>SQLite now, OTel later]
    end

    CLI --> ORCH
    GOV --> CLI
    GOV --> REG
    REG --> ORCH
    DEV --> REG
    EVAL --> REG
    EVAL --> ORCH
    ORCH <--> MODEL
    ORCH --> RAG
    ORCH --> SQL
    RAG --> KB
    CATALOG --> SQL
    CATALOG --> KB
    ORCH --> GUARD
    GUARD --> VERIFY
    VERIFY --> CLI
    ORCH --> TRACE
    GUARD --> TRACE
    ORCH --> OBS
    TRACE --> OBS

    classDef prototype fill:#dff3e4,stroke:#247a3d,stroke-width:2px,color:#15351d;
    classDef governance fill:#f4edff,stroke:#6d49a4,stroke-width:1.5px,color:#2f2145;
    class ORCH,MODEL,RAG,SQL,KB,GUARD,VERIFY,TRACE prototype;
    class GOV,REG,DEV,EVAL,OBS governance;
```

Green nodes are represented in the local vertical slice. Purple nodes describe the shared production operating model that would be added around it.

## Architecture principles

### Data follows classification

Factory and engineering data stays inside approved network and residency boundaries. Agents receive only the data needed for the current request. Cloud execution is allowed when the workload, contract, and classification permit it.

### Agents are registered products

An agent deployment is identified by a versioned bundle containing the graph, prompt, model, embedding model, tool schemas, retrieval index version, policies, and evaluation suite. Unversioned prompt edits are not production deployments.

### Tools are least-privilege interfaces

Agents call explicit tools with schemas and permissions. The manufacturing-data tool uses read-only DuckDB access, validates single `SELECT`/`WITH` statements, and applies a row limit. Retrieval and source tools expose citations and provenance.

### Evidence is part of the response contract

The CLI returns answer, status, evidence, limitations, and trace metadata. Numerical evidence includes SQL and source files. Knowledge evidence includes document paths, chunk IDs, headings, and scores. Refusal uses a defined status and explains what evidence is missing.

### Models are replaceable

The model gateway abstracts model identity and routing. Generation and embedding models are configuration, and every trace records both. A model change triggers regression tests for answer quality, tool behavior, citations, refusal, latency, and cost.

### Execution is bounded

The orchestrator limits graph steps, query rows, request duration, and tool permissions. Production adds concurrency limits, query cost limits, and timeouts enforced below the model.

## Component responsibilities

| Component | Responsibility | Production controls |
|---|---|---|
| CLI | Accept user questions and return evidence | Request IDs, structured responses, audit hooks |
| AI Factory control plane | Shared lifecycle for many agents | Approval workflow, ownership, version promotion |
| Agent registry | Store the deployable agent bundle | Immutable versions, signatures, rollback |
| Development templates | Standard graph, evidence, and test scaffolding | Approved dependencies and secure defaults |
| Evaluation suite | Verify behavior before release | Golden datasets, adversarial cases, release gates |
| Orchestrator | Run the bounded agent workflow | Step limits, checkpoints, retries, cancellation |
| Model gateway | Route generation and embedding requests | Model inventory, quotas, fallback, cost policy |
| Guardrails and verifier | Enforce input, output, and evidence policies | Policy versioning, prompt-injection tests, fail-closed paths |
| Data catalogue | Describe ownership, classification, schema, and lineage | Approval metadata and freshness checks |
| DuckDB service | Execute exact structured-data queries | Read-only identity, parser validation, timeout, row limit |
| RAG retrieval | Find relevant domain context | Index versioning, source filtering, minimum score |
| Knowledge records | Define KPIs, grain, evidence rules, and limitations | Review, owner, effective date, version history |
| Trace store / observability | Make behavior auditable and measurable | OpenTelemetry export, retention, PII controls |
| Langfuse | Optional LLM and agent trace analysis | Self-hosted or approved deployment, sampling |

## Primary data flow

### Answered request

1. The user submits a question through the CLI.
2. The CLI assigns a request ID and selects the approved agent version.
3. The orchestrator classifies the request and builds a retrieval query.
4. The model gateway produces an embedding for the query.
5. RAG retrieval selects versioned knowledge chunks and source metadata.
6. The orchestrator calls an exact data tool when counts, aggregations, or schema inspection are required.
7. DuckDB executes the validated read-only query and returns bounded results.
8. The model rewrites a verified draft into a user-facing answer.
9. The verifier checks required numbers, sensor names, citations, limitations, and forbidden causal claims.
10. The CLI prints the answer with evidence and trace metadata.
11. The trace store records the complete execution envelope for evaluation and audit.

### Controlled refusal

A request is routed to refusal when the required field or evidence source is absent. The schema is inspected, the missing fields are recorded as evidence, and the response returns `insufficient_evidence`. The model is not asked to fill the gap from general knowledge.

### Continuous improvement

Production user feedback, failed evaluations, refusal rates, latency, tool errors, model usage, and evidence-validation failures become inputs to the control plane. A new prompt, model, tool, or index version is evaluated and approved before promotion.

## Prototype mapping

| Architecture component | Local vertical slice |
|---|---|
| CLI | `src/zeiss_data_agent/__main__.py` |
| Orchestrator | LangGraph workflow in `src/zeiss_data_agent/agent.py` |
| Model gateway | Ollama API configuration for generation and embeddings |
| Structured data | `data/duckdb/manufacturing.duckdb` |
| Query control | SQL parser, single-statement check, row limit, read-only connection |
| RAG retrieval | SQLite index of 22 heading-level knowledge chunks |
| Knowledge records | Five Markdown records under `knowledge/` |
| Evidence verifier | Number, sensor-name, threshold, and causal-language checks |
| Trace store | `data/rag/traces.sqlite3` |
| Control plane | Represented as the production extension in this document |

## Important boundaries

- The prototype routes a small set of explicit demo intents. A production agent needs broader query planning and a larger evaluated coverage set.
- The dataset is public and anonymised. Real company data requires classification, access control, retention, and data-use approvals.
- The prototype's request IDs, evidence envelope, and trace format are designed to map to OpenTelemetry and Langfuse later.
- The on-premises decision concerns the protected data plane. Approved cloud workloads can use the same agent package and control-plane contracts.
