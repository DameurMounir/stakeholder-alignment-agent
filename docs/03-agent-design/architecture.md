# Controlled agent architecture

```mermaid
flowchart TD
    E[Frozen synthetic evidence] --> V[Manifest and exact-quote validation]
    V --> P[Rule, fixture, or optional model proposal]
    P --> C[Deterministic proposal verification]
    C --> A[Source-linked alignment packet]
    A --> H{Named human review}
    H -->|Confirm| D[Eligible for decision recording]
    H -->|Request revision| P
    H -->|Reject| X[Close without decision]
```

The provider never receives the evaluator answer key. It returns only typed
proposal fields and statement identifiers. Deterministic code resolves exact
quotes and digests, validates authority scopes, rejects unknown references,
and adds the immutable run metadata and human-authority limitations.

LangGraph is used only for explicit workflow state and a durable pause before
human review. It does not make the business decision.
