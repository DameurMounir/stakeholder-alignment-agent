# Review and decision state machine

```mermaid
stateDiagram-v2
    [*] --> AWAITING_HUMAN_REVIEW: verified analysis saved
    AWAITING_HUMAN_REVIEW --> CONFIRMED: one-use review token + matching digests
    AWAITING_HUMAN_REVIEW --> REVISION_REQUESTED: explicit human action
    AWAITING_HUMAN_REVIEW --> REJECTED: explicit human action
    CONFIRMED --> DECISION_RECORDED: sponsor + valid option + scoped approvals
```

A nonce may be consumed once. The ledger rejects replay, stale artifact or
analysis digests, duplicate runs, duplicate decisions, and export before human
confirmation. Every event is linked to the preceding event hash.
