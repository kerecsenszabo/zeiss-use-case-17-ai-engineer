# AI Factory architecture

## The idea

The AI Factory is a shared way to build, test, deploy and monitor many AI agents. It gives teams common security, data access, model serving and observability instead of rebuilding them for every use case.

The prototype implements one narrow agent through this larger design.

## Three layers

- **Control plane:** manages agent versions, approvals, tests, monitoring and the data catalogue.
- **Runtime:** runs the agent, calls models and tools, and checks the answer.
- **Data plane:** stores manufacturing data, knowledge documents and traces.

The production data plane stays inside the company network by default. Approved cloud services can be used when the data rules allow it.

![AI Factory architecture](../artifacts/architecture.png)

The diagram source is in [architecture.mmd](../artifacts/architecture.mmd).

## Request flow

1. A user asks a question through the CLI.
2. The gateway identifies the user and selects an approved agent version.
3. The agent retrieves relevant domain knowledge.
4. It calls an approved data tool when an exact answer is needed.
5. The language model rewords a verified draft.
6. The system checks the answer and returns its sources.
7. A trace records what happened.

The model is the writing layer. Code retrieves the rules and calculates the facts.

## Main principles

- Sensitive data stays in the approved network.
- Agents use only approved tools and data.
- Answers must include evidence.
- Missing evidence produces a controlled refusal.
- Models can be replaced without changing the agent contract.
- Every production agent has a complete version and can be rolled back.

## Prototype mapping

| Production part | Prototype |
|---|---|
| User entry point | CLI |
| Workflow | LangGraph |
| Models | Local Ollama models |
| Structured data | DuckDB |
| Knowledge retrieval | SQLite RAG index |
| Domain knowledge | Markdown files under `knowledge/` |
| Safety checks | Read-only SQL, limits and answer validation |
| Trace store | Local SQLite |

The prototype proves the core interaction. Authentication, a shared agent registry, production evaluation, central monitoring and managed deployment are planned production work.

## Boundaries

The prototype supports a small set of demo questions. It uses a public, anonymised dataset. Real company data needs access control, classification, retention rules and approved use.
