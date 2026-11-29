# Production readiness

## Current prototype

The local prototype already demonstrates:

- a CLI entry point;
- a controlled LangGraph workflow;
- local generation and embedding models;
- exact DuckDB queries;
- knowledge retrieval from Markdown documents;
- evidence validation and deterministic fallback;
- controlled refusal;
- local request traces.

The prototype proves the main interaction. It is not ready for company data or production traffic.

## What production adds

### Identity and access

- Company login and user permissions.
- Row or column limits for sensitive data.
- Separate service accounts for each component.
- Secrets managed outside source files.

### Data control

- Approved database views and read-only access.
- Query time, row and cost limits.
- Data ownership, classification and retention rules.
- A managed data catalogue.

### Agent control

- A registry for versioned agents.
- One release containing the code, prompt, model, tools, documents and index.
- Approval and rollback for every change.

### Testing

- Expected answers and sources.
- Refusals and unsupported questions.
- False causal claims.
- Prompt injection and unsafe tool use.
- Model and knowledge-index upgrades.

### Reliability

- Timeouts, retries and rate limits.
- Clear fallback behavior.
- Health checks and dependency monitoring.
- Capacity limits for models and databases.

### Observability

- Request, user and agent version.
- Retrieved sources and scores.
- SQL, row counts and timings.
- Model use, latency, errors and cost.
- A central trace store with suitable access and retention rules.

### Deployment

- Container images and pinned dependencies.
- An internal deployment platform.
- Development, test and production environments.
- Canary release and tested rollback.

## Rollout plan

1. **Pilot:** add login, permissions, query timeouts, stronger tests, versioning and central traces.
2. **Controlled rollout:** deploy on the internal platform, add the data catalogue, monitoring and rollback.
3. **Shared AI Factory:** reuse templates and shared model, retrieval, evaluation and monitoring services across teams.

## Interview answer

> “The prototype proves the agent and the evidence contract. Production readiness means adding security, governed data access, broader testing, versioned releases, monitoring and reliable deployment around the same design.”
