# Evidence boundary

The repository uses only original synthetic data. The fictional organization,
people, project, meetings, and decisions are not derived from Sherizon or any
customer, employer, university, or third party.

## Included evidence

- ten synthetic source notes with stable statement anchors;
- one stakeholder and decision-authority register;
- one topic register;
- one structured statement capture register;
- a manifest containing SHA-256 digests;
- an evaluator-only answer key.

## Controls established before agent logic

- source paths are repository-relative and remain under `case/`;
- every registered quote must occur exactly once in its declared source;
- every stakeholder and topic reference must resolve;
- source hashes are frozen in `case/manifest.json`;
- runtime code is forbidden from opening `case/expected/`.
