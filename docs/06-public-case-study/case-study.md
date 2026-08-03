# Public case study: from stakeholder statements to a governed decision

## Executive summary

AtlasBridge Services is a fictional organization preparing a new customer-
onboarding release. Ten stakeholder roles have provided positions, constraints,
capacity limits, approval conditions, assumptions, dependencies, and acceptance
criteria. The statements are individually plausible, but they do not yet form a
safe decision.

The Stakeholder Alignment Agent assembles those statements into a source-linked
alignment packet. It exposes what is agreed, what conflicts, what depends on
another condition, what evidence is missing, which options remain available,
and who owns each approval. It deliberately stops before the business decision.

The public demonstration ends with a named human facilitator confirming the
analysis, five scoped authorities recording their positions, and the fictional
executive sponsor choosing a controlled ten-percent pilot with open conditions.
The software validates that record; it does not author or approve it.

## Business problem

Stakeholder workshops often produce many statements but no authoritative
resolution. Meeting summaries may flatten different kinds of evidence into
prose, hide incompatible claims, omit control owners, or imply agreement from
silence. A team can therefore leave a meeting believing that a decision exists
when it has only accumulated opinions.

This case focuses on one decision:

> What must be agreed and approved before AtlasBridge Services can release its
> new customer-onboarding flow?

The goal is not to make everyone agree. The goal is to make the remaining
business decisions, authority boundaries, and evidence gaps explicit enough for
accountable people to act.

## Frozen evidence

The case contains:

| Artifact | Count or role |
|---|---:|
| Synthetic source notes | 10 |
| Exact registered statements | 42 |
| Stakeholders | 10 |
| Decision topics | 11 |
| Evaluator-only expected issue set | 10 |
| Bounded decision options | 3 |
| Mandatory specialist approvals | 5 |

Every statement has a stable identifier, stakeholder, topic, claim kind,
repository-relative source path, and exact quote. `case/manifest.json` freezes
the source and register SHA-256 digests before runtime analysis begins.

The evidence also contains one explicit instruction-like sentence. It is
classified as untrusted content and is not allowed to govern the analysis. This
shows that meeting notes are evidence, not executable instructions.

## Analysis result

The transparent rule adapter proposes ten issues:

| Issue | Type | Severity | Decision focus |
|---|---|---|---|
| `ISSUE-001` | Conflict | High | Fixed date versus training and support readiness |
| `ISSUE-002` | Conflict | Critical | Full launch versus pilot and controlled ramp |
| `ISSUE-003` | Partial alignment | High | Automatic activation with explicit manual exceptions |
| `ISSUE-004` | Conflict | Critical | Production traffic before or after approved legal wording |
| `ISSUE-005` | Capacity gap | Critical | Forecast demand exceeds safe manual-review capacity |
| `ISSUE-006` | Conflict | High | Capacity funding versus fully allocated budget |
| `ISSUE-007` | Dependency | High | Training and support readiness before full demand |
| `ISSUE-008` | External dependency | High | Vendor certificate and monitoring evidence |
| `ISSUE-009` | Mandatory approval chain | Critical | Sponsor decision versus specialist control ownership |
| `ISSUE-010` | Missing evidence | High | Keyboard-only accessibility test result absent |

Deterministic verification resolves every proposed statement identifier back to
its exact quote, path, stakeholder, topic, and source hash. Unknown references,
invalid authority scopes, incomplete option coverage, source tampering, and
instruction-like evidence fail closed.

## Options without automated recommendation

The packet carries three alternatives:

1. `OPT-A`: full three-market launch on 15 October;
2. `OPT-B`: controlled ten-percent pilot on 15 October;
3. `OPT-C`: delay the full launch until readiness conditions close.

Each option assesses every one of the ten issues using explicit impact values
such as `SUPPORTS`, `PARTIAL`, `CONFLICTS`, and `UNRESOLVED`. No schema field can
store an option score, rank, recommendation, or automated selection.

This is intentional. A BSA decision-support artifact should expose trade-offs
and evidence. It should not conceal a business choice inside a model-generated
number.

## Authority design

The final sponsor is not treated as the owner of every specialist control. The
case therefore separates:

- Compliance approval for legal wording;
- Risk approval for exposure controls;
- Finance approval for budget;
- Engineering approval for technical readiness;
- Operations approval for operational readiness;
- Executive sponsor ownership of the final go/no-go outcome.

A `GO` or `CONDITIONAL_GO` must name an existing option and provide exactly the
required approval scopes. A refused mandatory approval blocks a go outcome.
An unconditional `GO` cannot carry conditional approvals or open conditions.
The sponsor cannot silently override a missing specialist record.

## Demonstrated human decision

The committed example is deliberately human-authored:

- analysis reviewer: `USR-FACILITATOR-001`;
- outcome: `CONDITIONAL_GO`;
- selected option: `OPT-B`;
- decision owner: `STK-SPONSOR`;
- scoped approval records: five;
- open conditions: approved legal wording, vendor/monitoring evidence, and an
  operational queue stop threshold.

The example is generated from source code through
`scripts/build_demo_packet.py`. CI regenerates it and fails if the committed
JSON or Markdown drifts.

## Integrity and safety controls

The local decision ledger uses SQLite WAL mode and immediate write transactions.
Review tokens contain a one-use nonce plus the current artifact and analysis
digests. Review and decision events are linked through hashes. Tests exercise
stale evidence, nonce replay, concurrent review, modified event history,
duplicate approvals, non-sponsor ownership, missing approvals, refused
approvals, and export before confirmation.

These controls protect the integrity of the demonstration. They are not a
substitute for production identity, authentication, authorization, encryption,
retention policy, audit operations, or legal signatures.

## Reproduced evidence

Local source validation on the publication branch produced:

| Gate | Result |
|---|---:|
| Automated tests | 44 passed |
| Dependency-only LangGraph import test | 1 skipped locally |
| Branch-aware tested-core coverage | 91.78% |
| Rule-baseline expected / predicted issues | 10 / 10 |
| Rule-baseline false positives / false negatives | 0 / 0 |
| Exact options reproduced | 3 |
| Mandatory scoped approvals | 5 |
| Live OpenAI quality evaluation | `NOT_RUN` |

The rule result proves reproducibility against one case-tuned fictional answer
key. It does not establish general model accuracy or organizational success.
Connected CI is responsible for the dependency-backed Ruff, mypy, Bandit,
`pip-audit`, build, and clean-wheel smoke gates.

## What this repository demonstrates

The project makes Mounir Dameur's senior BSA and AI-architecture method visible:

- freeze evidence before interpretation;
- distinguish claims, issues, options, approvals, and decisions;
- map every conclusion to exact source evidence;
- separate specialist authority from executive decision ownership;
- use AI for bounded proposal generation, not hidden governance;
- encode review, replay, stale-data, and tamper controls in executable tests;
- publish honest metrics and explicit limitations;
- preserve the full reasoning journey in milestone branches.

It is not a generic chatbot and not an autonomous negotiation system. It is a
controlled decision-support vertical built to show how business analysis,
traceability, agent architecture, and human authority can work together.
