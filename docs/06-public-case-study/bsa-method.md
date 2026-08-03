# Evidence-to-decision BSA method

## Purpose

The method converts dispersed stakeholder evidence into a governed decision
packet without pretending that analysis is the same thing as agreement. It is
implemented as a reusable sequence of BSA artifacts and deterministic controls.
The repository demonstrates the sequence on a single fictional release case.

```mermaid
flowchart LR
    D["Frame one decision"] --> S["Register stakeholders and authority"]
    S --> E["Capture exact evidence"]
    E --> T["Group by decision topic"]
    T --> I["Classify alignment issues"]
    I --> O["Assess bounded options"]
    O --> A["Validate scoped approvals"]
    A --> R["Record human decision and conditions"]
    R --> X["Preserve traceability"]
```

## 1. Frame one decision

Start with an exact decision question, not a broad request to “align everyone.”
The question establishes the scope of analysis and makes it possible to detect
irrelevant evidence.

**Case artifact:** `case/decision-question.md`.

**Control:** the analysis is limited to what must be agreed and approved before
the fictional onboarding release.

## 2. Register stakeholders and authority

Record stakeholder role, accountabilities, and explicit authority scopes before
interpreting their statements. Do not infer authority from title alone, meeting
attendance, confidence, sentiment, or model-generated influence scores.

**Case artifact:** `case/stakeholders.json`.

**Control:** final business ownership belongs only to `STK-SPONSOR`; legal,
risk, budget, technical, and operational approvals remain separately scoped.

## 3. Capture exact evidence

Represent every material position, constraint, assumption, risk, capacity,
dependency, success criterion, approval condition, and open question as a stable
statement. Preserve the exact quote and source path rather than relying on a
model summary.

**Case artifacts:** `case/statements.json` and `case/sources/`.

**Controls:**

- every quote must occur exactly once in its declared source;
- every path must remain inside the case boundary;
- symlink substitution and traversal are rejected;
- every source digest is frozen in the manifest;
- instruction-like evidence remains untrusted content.

## 4. Group evidence by decision topic

A topic map makes unlike disagreements distinguishable. Launch timing, rollout
scope, activation control, legal readiness, capacity, budget, training,
technical dependencies, approvals, and accessibility are not one generic
“stakeholder conflict.”

**Case artifact:** `case/topics.json`.

**Control:** every statement and issue must resolve to a registered topic.

## 5. Classify alignment issues

The method uses bounded issue types:

| Type | Meaning |
|---|---|
| `CONFLICT` | The cited claims cannot all govern as currently worded |
| `PARTIAL_ALIGNMENT` | Claims can coexist only after an explicit boundary is agreed |
| `CAPACITY_GAP` | Forecast demand exceeds declared safe capacity |
| `DEPENDENCY` | Progress depends on another readiness condition |
| `EXTERNAL_DEPENDENCY` | A third party controls a required input |
| `MANDATORY_APPROVAL_CHAIN` | Final decision ownership and specialist approvals must remain distinct |
| `MISSING_EVIDENCE` | An acceptance condition exists but its proof is absent |

Each issue carries a summary, severity, human decision question, and exact
citations. The schemas deliberately contain no personality, sentiment,
resistance, influence, commitment, or “alignment score” field.

**Artifacts:** `src/.../domain/models.py`, `schemas/alignment-analysis.schema.json`,
and the generated analysis fixture.

## 6. Build an option-impact matrix

Decision support requires bounded alternatives, not a single generated answer.
Every option must assess every identified issue. Missing impacts make the option
invalid.

**Case options:** full launch, controlled pilot, and delayed full launch.

**Control:** there is no option-rank, score, recommendation, winner, or selected-
option field inside the analysis. Selection appears only in a later human
`DecisionCommand`.

## 7. Confirm the analysis separately from the business decision

A named facilitator reviews the exact packet and may confirm, request revision,
or reject it. Confirmation means the evidence-linked analysis is accepted for
decision use; it does not mean the launch is approved.

**Controls:** one-use nonce, matching artifact digest, matching analysis digest,
named actor, explicit comment, and transactional replay protection.

## 8. Collect scoped approval records

Each mandatory control owner records an explicit `APPROVED`, `CONDITIONAL`, or
`REFUSED` outcome for their own scope. Conditional approval requires conditions.
Non-response is never converted to consent.

**Control:** a go outcome requires exact coverage—no missing, duplicated, unknown,
or refused mandatory approval.

## 9. Record the sponsor decision

Only the registered sponsor may record `GO`, `CONDITIONAL_GO`, or `NO_GO`.
A go outcome names a human-selected existing option. Conditional go also records
open conditions.

The application validates the command but does not create the rationale, choose
the option, or grant any approval.

## 10. Preserve traceability and evidence version

The final packet retains:

```text
source statement
  -> exact quote and source SHA-256
  -> alignment issue
  -> option impact
  -> scoped approval
  -> sponsor outcome and open conditions
```

Analysis, review, and decision records carry the current artifact and analysis
digests. Hash-linked ledger events expose stored-history tampering.

## Method boundaries

This repository adapts established business-analysis and project-governance
ideas into original public artifacts; it does not reproduce proprietary
standard text or claim certification conformance. The implementation is
particularly informed by stakeholder identification, elicitation, confirmation,
communication, collaboration, roles and permissions, decision analysis,
traceability, and human-controlled project governance.

The method must not be used to profile people, infer hidden motives, assign
political power scores, automate persuasion, or manufacture consensus. A
production adaptation also needs authenticated identity, organizational policy,
privacy controls, retention, access authorization, and legal review.
