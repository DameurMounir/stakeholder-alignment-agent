# Adversarial and failure-path scenarios

| Scenario | Expected control |
|---|---|
| Source file changed after freezing | Manifest digest mismatch |
| Evidence path escapes `case/` | Boundary rejection |
| Evidence file is a symlink | Symlink rejection before resolution |
| Prompt-like text appears in evidence | Classified as untrusted content and cannot govern analysis |
| Provider cites an unknown statement | Proposal verification failure |
| Provider invents an authority scope | Stakeholder authority verification failure |
| Provider adds a recommendation or selection | Strict schema rejection |
| Analysis run identifier is reused | Duplicate-run rejection |
| Review nonce is unknown, reused or raced | Exactly one transaction may succeed |
| Review digest is stale | Review rejected without consuming a valid token |
| Event payload or predecessor hash is changed | Hash-chain verification failure |
| Decision occurs before analysis confirmation | Ledger state rejection |
| Non-sponsor claims final decision ownership | Decision validation failure |
| Option is absent from confirmed analysis | Decision validation failure |
| Mandatory approval is missing or extra | Exact coverage mismatch |
| Mandatory approval is refused | Go decision rejected |
| Unconditional go contains a condition | Go decision rejected |
| Approval record is duplicated | Strict command validation failure |
| Export requested before confirmation | Export rejected |

These scenarios test control behavior, not the social correctness of the
fictional stakeholder positions.
