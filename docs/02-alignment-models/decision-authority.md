# Decision authority model

A final business decider does not automatically own every specialist control.
The fictional case therefore records authority as scoped capabilities rather
than a single RACI letter.

```mermaid
flowchart LR
    A[Alignment facilitator
assembles evidence] --> B[Control owners
record scoped approvals]
    B --> C[Executive sponsor
records go / no-go]
    C --> D[Decision record
bound to evidence digest]
```

The agent can display this chain and identify missing entries. It cannot grant
an approval, convert non-response into approval, or decide that one authority
scope overrides another.
