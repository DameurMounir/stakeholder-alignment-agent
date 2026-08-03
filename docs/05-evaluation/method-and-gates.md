# Evaluation method and release gates

## What is evaluated

The evaluator compares the transparent rule adapter with the locked answer key
for one frozen fictional case. Runtime adapters cannot access
`case/expected/answer-key.json`; only the evaluation script reads it.

An issue counts as an exact match only when all of these fields agree:

- topic;
- issue type;
- severity;
- decision question;
- unordered set of cited statement identifiers.

Decision options are checked by identifier, label and description. Every option
must assess every detected issue. Evidence controls separately verify exact
quotes, source paths and SHA-256 digests.

## Release gates

| Gate | Required result |
|---|---|
| Frozen case | Manifest, statement anchors, quotes and digests verify |
| Domain contracts | Strict schemas reject extra authority or ranking fields |
| Rule baseline | Generated result matches committed evaluation artifacts |
| Human boundary | Analysis pauses before confirmation or decision |
| Decision authority | Sponsor ownership and exact scoped approval coverage |
| Replay/staleness | One-use nonce and current artifact/analysis digests |
| Storage integrity | Hash-chained events and stored-payload digest checks |
| Adversarial tests | All listed failure paths pass closed |
| Coverage | At least 90% branch-aware coverage for the tested core |
| Public boundary | Current tree and complete branch history scan clean |
| Static/dependency security | Bandit and strict `pip-audit` pass |
| Distribution | Wheel/sdist contents and clean-wheel CLI smoke test pass |

The optional Streamlit view and LangGraph integration shell are excluded from
coverage arithmetic because they are dependency-backed presentation and
orchestration seams. Their authority contracts remain tested through the core
services and adapter interfaces.

## Honest interpretation

A perfect score here means agreement with a deliberately case-tuned synthetic
answer key. It does not establish performance on unseen projects, live meeting
transcripts, other languages, organizational politics, or production data. It
also does not prove that any option is commercially or legally correct.
