# Stakeholder Alignment Agent

![Stakeholder Alignment Agent social preview](assets/social-preview.png)

[![CI](https://github.com/DameurMounir/stakeholder-alignment-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/DameurMounir/stakeholder-alignment-agent/actions/workflows/ci.yml)
![Python 3.12 and 3.13](https://img.shields.io/badge/Python-3.12%20%7C%203.13-255A8B)
[![Apache 2.0](https://img.shields.io/badge/code-Apache--2.0-0F766E)](LICENSE)
[![Synthetic data CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-7C3AED)](DATA_LICENSE.md)

**Turn competing stakeholder evidence into an auditable alignment packet—without
letting AI choose the business decision.**

This public case study turns a fictional launch-readiness evidence pack into an
exact, source-linked decision packet. A transparent rule adapter, stable fixture,
or optional typed model adapter may propose alignment issues and bounded options.
Deterministic controls verify every reference. Named people retain review,
approval, and final decision authority.

> **Decision question:** What must be agreed and approved before AtlasBridge
> Services can release its new customer-onboarding flow?

## See the decision room

![Static preview of the Stakeholder Alignment Decision Room](assets/interface-demo.png)

*Static preview generated from the committed synthetic case and interface
contract. It is not evidence of a hosted deployment.*

The committed demonstration reaches a human-confirmed `CONDITIONAL_GO` for a
controlled pilot only after five scoped authorities record their positions. The
agent does not select that option or record that decision. Review the
[human-confirmed Markdown packet](examples/human-confirmed-alignment-packet.md),
[machine-readable packet](examples/human-confirmed-alignment-packet.json), and
[human-authored decision command](examples/decision-command.json).

| Reproduced observation | Result |
|---|---:|
| Exact source statements | 42 |
| Stakeholders / decision topics | 10 / 11 |
| Source-linked alignment issues | 10 |
| Decision options | 3, deliberately not ranked |
| Mandatory scoped approvals | 5 |
| Agent-made business decisions | 0 |
| Local automated tests | 44 passed; 1 dependency-only skip |
| Branch-aware core coverage | 91.78% |

These figures describe this repository and its frozen fictional case. The
perfect rule-baseline score is deliberately case-tuned and is **not** a claim of
model accuracy, generalization, production readiness, or business success.

## One visible alignment problem

Three stakeholders make materially different rollout claims:

| Source | Exact position |
|---|---|
| Executive sponsor | The first public release should include every standard-risk applicant in all three launch markets. |
| Risk lead | Risk will approve only a ten-percent controlled pilot for the first fourteen calendar days. |
| Operations lead | A twenty-five-percent weekly ramp is acceptable if daily queues stay below 300 open cases. |

The analysis records a `CRITICAL` rollout-scope conflict, retains the exact
source citations, and asks which boundary should govern. It presents three
fully assessed options—full launch, controlled pilot, or delayed full launch—
without assigning a score, recommendation, or winner.

A second critical issue separates legal readiness from delivery enthusiasm:
Product assumes consent wording can follow launch, while Compliance and
Engineering require approved wording before production traffic. The system does
not decide which claim wins; it makes the required human decision explicit.

## How the controlled workflow operates

```mermaid
flowchart LR
    A["Frozen synthetic evidence"] --> B["Validate paths, quotes and SHA-256"]
    B --> C["Provider proposes issues, options and approvals"]
    C --> D["Deterministic verification"]
    D --> E{"Named human review"}
    E -->|Confirm| F["Scoped control-owner approvals"]
    E -->|Revise or reject| C
    F --> G["Sponsor records go / conditional go / no-go"]
    G --> H["Digest-bound JSON and Markdown packet"]
```

The design separates five kinds of authority:

| Lane | Responsible for | Cannot do |
|---|---|---|
| Rule, fixture, or model adapter | Propose issue labels, decision questions, option impacts, and approval requirements | Read the answer key, rank stakeholders, select an option, approve, or act externally |
| Deterministic controls | Resolve exact quotes and hashes; validate IDs, paths, topics, scopes, schemas, and complete option coverage | Invent meaning, infer motives, or waive a control |
| Human facilitator | Confirm, reject, or request revision of the analysis | Present an unreviewed packet as an approved decision |
| Scoped control owners | Approve, condition, or refuse only their assigned legal, risk, budget, technical, or operational control | Approve another role's scope or make the sponsor decision |
| Executive sponsor | Record the final business outcome and human-selected option | Convert a missing or refused mandatory approval into consent |

The system never treats silence as agreement. Every accepted review action is
bound to the run ID, current artifact digest, current analysis digest, named
actor, and a one-use nonce. The local ledger also maintains a hash-linked event
sequence and rejects replay, stale evidence, tampered history, duplicate
approvals, and unauthorized decision ownership.

## The BSA method made visible

This repository is a technology demonstration and a public business-analysis
case study. The value comes from the analysis artifacts, not from calling one
model prompt an “agent.”

| BSA artifact | Public proof in this repository |
|---|---|
| Decision framing | One exact decision question and explicit success boundary |
| Stakeholder register | Ten named fictional roles with accountabilities and scoped authority |
| Evidence register | Forty-two exact statements linked to ten committed source notes |
| Topic map | Eleven decision topics separating timing, scope, controls, capacity, budget, dependencies, approvals, and accessibility |
| Alignment issue register | Conflicts, partial alignment, capacity gaps, dependencies, mandatory approvals, and missing evidence |
| Option-impact matrix | Three bounded options, each assessing every identified issue without ranking |
| Authority matrix | Sponsor decision ownership kept separate from five specialist approval scopes |
| Decision record | Human rationale, selected option, open conditions, approvals, timestamps, and evidence digests |
| Traceability | Statement ID → exact quote → source path → source hash → issue → option impact → decision |

Read the detailed [BSA method](docs/06-public-case-study/bsa-method.md) and
[case study](docs/06-public-case-study/case-study.md).

## Run it locally

Prerequisites: Python 3.12 or 3.13 and
[`uv`](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/DameurMounir/stakeholder-alignment-agent.git
cd stakeholder-alignment-agent
uv sync --all-extras --group dev
uv run stakeholder-alignment-agent --repo . validate
uv run streamlit run src/stakeholder_alignment_agent/presentation/streamlit_app.py
```

The default demonstration is local, provider-free, and uses only committed
synthetic evidence. It requires no API key and performs no external write.
Dependency resolution creates a local `uv.lock`; the CI workflow is configured
to resolve and audit the declared environment for Python 3.12 and 3.13.

### Command-line decision journey

```bash
uv run stakeholder-alignment-agent --repo . analyze \
  --provider rule \
  --run-id RUN-DEMO-001

uv run stakeholder-alignment-agent --repo . show \
  --run-id RUN-DEMO-001

uv run stakeholder-alignment-agent --repo . issue-review \
  --run-id RUN-DEMO-001
```

A named reviewer must then submit the exact one-use nonce and matching artifact
and analysis digests. Confirmation approves only the analysis packet. A separate
human-authored command records the sponsor decision and all mandatory scoped
approvals. Follow the [complete quick start](docs/04-working-vertical/quickstart.md).

To reproduce the committed public packet without an API key:

```bash
uv run python scripts/build_demo_packet.py
git diff --exit-code -- examples
```

## Analysis adapters

| Adapter | Purpose | Release evidence |
|---|---|---|
| `rule` | Transparent, provider-free demonstration tuned to this frozen case | Reproducibly evaluated |
| `fixture` | Stable offline integration and failure-path testing | Excluded from quality scoring |
| `openai` | Optional typed Responses API interpretation with no tools | Implemented and fake-client tested; live evaluation `NOT_RUN` |

The provider receives no evaluator answer key, cannot write source files, and
cannot confirm analysis, grant approvals, select an option, or record a decision.
Strict schemas reject extra ranking, recommendation, authority, and action
fields. Provider failures and malformed responses fail closed.

## Evaluation without inflated claims

The public answer key is used only by the evaluator, never by runtime adapters.
For this locked case, the rule baseline reproduced all ten expected issues with
zero false positives and zero false negatives, exactly reproduced three options,
and resolved forty citation occurrences to thirty-seven unique source
statements. It did not cite the embedded instruction-like statement.

That result proves agreement with **one intentionally case-tuned synthetic
answer key**. It does not demonstrate performance on unseen projects, live
meeting transcripts, different languages, organizational politics, or customer
data. The optional OpenAI adapter has not received a live quality evaluation in
this release.

Reproduce the result:

```bash
uv run python scripts/evaluate_rule_baseline.py
git diff --exit-code -- evaluation/results
```

Read the [evaluation method and gates](docs/05-evaluation/method-and-gates.md),
[rule-baseline result](evaluation/results/rule-baseline.md), and
[adversarial scenario matrix](docs/05-evaluation/adversarial-scenarios.md).

## Architecture and controls

```mermaid
flowchart TD
    P["CLI and optional Streamlit"] --> S["Alignment application service"]
    S --> R["Rule, fixture, or typed OpenAI adapter"]
    R --> V["Deterministic proposal verifier"]
    V --> A["Immutable alignment analysis"]
    A --> W["LangGraph human-review pause"]
    A --> L["SQLite WAL review ledger"]
    L --> D["Scoped approvals and sponsor decision"]
    D --> X["Human-confirmed JSON and Markdown export"]
```

Important controls include:

- fully synthetic `AtlasBridge Services` data and no private company material;
- exact-quote citation resolution before any proposed issue is trusted;
- repository-relative containment, symlink rejection, and source SHA-256 checks;
- no sentiment, personality, resistance, influence, or stakeholder-score fields;
- no option rank, recommendation, automated selection, or silent-consent path;
- strict sponsor ownership plus exact specialist-approval coverage;
- one-use review nonces, stale-digest rejection, and hash-linked ledger events;
- prompt-injection, path traversal, replay, concurrency, tampering, and authority-
  bypass tests;
- read-only GitHub Actions permissions with no model secret or deployment job;
- reproducible schemas, fixtures, evaluation results, and demonstration exports.

The local actor identifiers are integrity bindings, not identity verification,
access control, electronic signatures, or legal non-repudiation. This is a
portfolio case study, not a production governance service.

## Six-branch public method

The milestone branches preserve the reasoning and delivery sequence:

| Branch | Public proof |
|---|---|
| `01-case-and-evidence` | Fictional decision, 42-statement evidence pack, stakeholder/topic registers, manifest, and locked answer key |
| `02-alignment-models` | Claim taxonomy, issue register, option-impact matrix, authority scopes, and traceability contracts |
| `03-agent-and-controls` | Typed adapters, deterministic evidence verification, provider limits, and human-review pause |
| `04-working-decision-room` | Complete analyze → confirm → approve → decide → export vertical with local ledger |
| `05-evaluation-and-safety` | Honest metrics, adversarial controls, CI, security, schemas, and distribution gates |
| `06-public-case-study` | Visual README, reproducible public packet, BSA method, demo script, and launch material |

The final product is one controlled vertical—not a collection of agents created
for appearance.

## Project map

| Path | Contents |
|---|---|
| [`case/`](case/) | Frozen fictional evidence, stakeholder/topic registers, answer key, source notes, and fixtures |
| [`src/stakeholder_alignment_agent/`](src/stakeholder_alignment_agent/) | Domain models, providers, controls, workflow, storage, CLI, and optional UI |
| [`examples/`](examples/) | Deterministically reproduced human-confirmed packet and decision command |
| [`docs/`](docs/) | Problem, BSA method, architecture, authority, controls, evaluation, and public case study |
| [`evaluation/`](evaluation/) | Method outputs and honest rule/OpenAI status records |
| [`schemas/`](schemas/) | Generated JSON Schemas for case, analysis, review, and decision contracts |
| [`tests/`](tests/) | Unit, integration, security, concurrency, evaluation, and package proofs |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | Two-version quality, security, drift, audit, and package gate |

## Limitations

- The rule baseline is intentionally tuned to one frozen fictional case.
- The live OpenAI adapter evaluation is `NOT_RUN`.
- The project does not infer intent, influence, sentiment, commitment, or
  organizational power from text.
- The local reviewer and approver identifiers are not authenticated identities.
- The application does not negotiate, send communications, update source
  documents, or execute a business decision.
- Production use would require identity, authorization, retention, privacy,
  encryption, audit export, operational monitoring, and organization-specific
  governance.
- The release makes no legal, regulatory, organizational-alignment, or business-
  outcome claim.

See the [five-minute demonstration script](docs/06-public-case-study/demo-script.md),
[research foundations](docs/06-public-case-study/research-foundations.md), and
[public launch content](docs/06-public-case-study/launch-content.md).

## Licence

Original software is licensed under the [Apache License 2.0](LICENSE). Original
synthetic case data and documentation are licensed under
[CC BY 4.0](DATA_LICENSE.md). Third-party names and standards remain the property
of their respective owners; this project is not endorsed by IIBA, ISO,
LangChain, OpenAI, or any fictional stakeholder.
