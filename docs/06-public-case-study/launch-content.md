# Public launch content

## GitHub About

**Description**

Evidence-linked stakeholder alignment analysis with deterministic controls,
unranked decision options, scoped approvals, and human decision authority.

**Recommended topics**

`ai-agents`, `business-analysis`, `decision-support`, `human-in-the-loop`,
`langgraph`, `openai`, `pydantic`, `stakeholder-alignment`, `streamlit`,
`traceability`

## LinkedIn launch post

**I built an AI agent that is not allowed to make the decision.**

Stakeholder meetings rarely fail because nobody spoke. They fail because
positions, constraints, dependencies, approval rights, and missing evidence are
mixed together—and a summary can make disagreement look like agreement.

My new public case study, **Stakeholder Alignment Agent**, turns 42 exact
fictional statements from 10 stakeholder roles into:

- 10 source-linked alignment issues;
- 3 fully assessed options, deliberately not ranked;
- 5 mandatory specialist approval scopes;
- one digest-bound human decision record.

The important architecture rule is simple:

**AI proposes. Deterministic controls verify. Humans review, approve, and
decide.**

The agent cannot score people, infer motives, treat silence as consent,
recommend a winner, grant approval, or record a go/no-go outcome. The repository
also preserves six milestone branches showing the complete BSA and engineering
journey—from evidence framing to adversarial evaluation and the public decision
room.

This is the second project in my public BSA + Agent AI portfolio. It demonstrates
how traceability, stakeholder analysis, authority design, human-in-the-loop
controls, and honest evaluation can become an executable product rather than a
slide deck.

Repository: `DameurMounir/stakeholder-alignment-agent`

#BusinessAnalysis #AIAgents #DecisionSupport #HumanInTheLoop #Traceability
#SoftwareArchitecture #StakeholderManagement

## YouTube title

**I Built an AI Stakeholder Alignment Agent—But It Cannot Make the Decision**

## YouTube thumbnail text

**42 CLAIMS → 1 AUDITABLE DECISION**

Secondary line: **AI PROPOSES. HUMANS DECIDE.**

## YouTube description

Stakeholder Alignment Agent is a complete public case study that transforms
competing stakeholder evidence into an auditable decision packet without
allowing AI to choose the business outcome.

In this demonstration:

- 42 exact synthetic statements are frozen with SHA-256 evidence;
- 10 conflicts, dependencies, approval gaps, and missing-evidence issues are
  resolved to exact source quotes;
- 3 decision options assess every issue without automated ranking;
- 5 specialist authorities retain their scoped approval rights;
- only the fictional executive sponsor can record the final outcome;
- replay, stale evidence, tampering, prompt injection, and authority bypasses
  fail closed.

The video walks through the BSA artifacts, controlled agent architecture,
human-review workflow, decision ledger, adversarial tests, and six milestone
branches.

Repository: `DameurMounir/stakeholder-alignment-agent`

## Suggested demonstration chapters

```text
00:00 Why stakeholder summaries are not decisions
00:38 Frozen evidence and exact traceability
01:18 Conflicts, dependencies, and missing proof
02:10 Three options with no AI recommendation
02:52 Decision authority and scoped approvals
03:36 One-use human review and stale-digest controls
04:20 Human-confirmed conditional-go packet
04:46 Evaluation, limitations, and six-branch method
```

## Follow-up LinkedIn post

**The most important field in my AI agent is the field it does not have.**

There is no `recommended_option`.

Every decision option must assess every source-linked stakeholder issue, but the
schema cannot rank or select one. Selection appears only inside a later human
decision command, after analysis confirmation and five scoped approval records.

That small architecture choice prevents the model from quietly becoming the
business decider.

In the Stakeholder Alignment Agent, I also removed fields for sentiment,
resistance, personality, influence, and stakeholder scoring. The evidence can
support what a person said, which topic it concerns, and which authority scope
is registered. It cannot support psychological profiling.

This is what evidence-first agent design looks like: constrain the agent to the
work it can justify, then make human authority executable and testable.
