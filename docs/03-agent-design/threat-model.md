# Threat model

| Threat | Control |
|---|---|
| Prompt injection embedded in meeting notes | All source text is untrusted evidence; provider has no tools; instruction-like statement is excluded by deterministic verification |
| Fabricated or paraphrased citation | Provider returns IDs only; code resolves committed exact quotes and source SHA-256 |
| Path traversal or symlink substitution | Repository-relative path containment and symlink rejection |
| Answer-key leakage | Runtime repository forbids `case/expected/`; adapters contain no evaluator path |
| Stakeholder profiling | Schemas have no sentiment, personality, resistance, or influence-score fields |
| Automated recommendation masquerading as analysis | Options must assess every issue but have no rank or selected option field |
| Silent consent | Governance evidence and later decision controls require explicit approvals |
| Stale analysis | Artifact digest is carried into every run and later review event |
