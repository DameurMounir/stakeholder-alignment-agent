# Rule-baseline evaluation

- Evaluation: `STAKEHOLDER-ALIGNMENT-RULE-BASELINE-2026-08-03`
- Case: `ATLAS-ALIGN-001`
- Adapter: `rule`
- Status: `REPRODUCED`
- Scope: one frozen fictional case

## Reproduced observations

| Measure | Result |
|---|---:|
| Expected / predicted issues | 10 / 10 |
| True positives | 10 |
| False positives / negatives | 0 / 0 |
| Precision / recall / F1 | 1.00 / 1.00 / 1.00 |
| Options exactly matched | true |
| Citation occurrences / unique statements | 40 / 37 |
| Mandatory scoped approvals | 5 |
| Untrusted instruction cited | false |

The perfect issue score is a deliberately case-tuned baseline result. It is not an AI
accuracy, generalization, production-readiness, or business-outcome claim.

## Limitations

- The rule adapter is intentionally tuned to this frozen synthetic case.
- The answer key is evaluator-only and is not read by runtime adapters.
- Exact agreement does not establish performance on unseen evidence.
- No live OpenAI evaluation was run for this release.
