# Alignment analysis method

The project separates five concepts that are often collapsed into a vague
"stakeholder conflict" label:

| Concept | Meaning in this repository |
|---|---|
| Claim | An exact attributed statement about a position, need, constraint, assumption, authority, condition, risk, capacity, or dependency |
| Alignment issue | A source-linked relation that requires human attention |
| Decision option | A bounded course of action with an impact statement for every issue |
| Approval requirement | A scoped control-owner approval that cannot be replaced by the final business decision |
| Decision record | A human-authored outcome bound to the exact evidence version |

## Issue types

- `CONFLICT`: claims cannot all govern as currently worded.
- `PARTIAL_ALIGNMENT`: claims can coexist after an explicit boundary is agreed.
- `CAPACITY_GAP`: forecast demand exceeds declared safe capacity.
- `DEPENDENCY`: progress depends on another readiness condition.
- `EXTERNAL_DEPENDENCY`: a third party controls a required input.
- `MANDATORY_APPROVAL_CHAIN`: final authority and scoped approvals must be kept distinct.
- `MISSING_EVIDENCE`: an acceptance condition exists but its proof is absent.

The method does not use sentiment, personality, resistance, influence, or
"alignment scores". Such scores would imply knowledge the evidence does not
support and could unfairly profile participants.
