# Five-minute demonstration script

## 0:00–0:35 — Frame the business problem

Open the repository README and say:

> This is not an autonomous meeting bot. It is a controlled stakeholder-
> alignment vertical. It turns exact evidence into a decision packet while
> keeping review, specialist approvals, and the final business decision human.

Point to the decision question and the four headline numbers: 42 statements, 10
issues, 3 unranked options, and 5 scoped approvals.

## 0:35–1:15 — Show the frozen evidence

Open `case/statements.json` and one source note. Show that every statement has a
stable ID, stakeholder, topic, kind, exact quote, and path. Then open
`case/manifest.json` and point to the SHA-256 digests.

Explain that the evidence was frozen before agent logic. Mention the explicit
instruction-like statement and that it remains untrusted evidence rather than an
instruction to the system.

Run:

```bash
uv run stakeholder-alignment-agent --repo . validate
```

## 1:15–2:10 — Produce the alignment analysis

Run:

```bash
uv run stakeholder-alignment-agent --repo . analyze \
  --provider rule \
  --run-id RUN-LIVE-DEMO-001

uv run stakeholder-alignment-agent --repo . show \
  --run-id RUN-LIVE-DEMO-001
```

Open the decision room and focus on three issues:

1. full launch versus ten-percent pilot and weekly ramp;
2. legal wording before versus after production traffic;
3. forecast demand exceeding safe operations capacity.

Show that each issue keeps exact citations and asks a decision question. Do not
present the rule baseline as general AI accuracy.

## 2:10–2:50 — Show options without ranking

Open the option view. Explain that all three alternatives assess every issue,
but the analysis contains no score, recommendation, or selected option.

Say:

> The agent helps the decision maker see trade-offs. It is not allowed to hide a
> business choice inside a confidence score.

## 2:50–3:35 — Show authority separation

Open the authority view. Identify the five mandatory scopes: legal, risk,
budget, technical readiness, and operational readiness. Then identify the
executive sponsor as the final decision owner.

Explain that a sponsor decision cannot replace missing specialist approval and
that silence is never consent.

## 3:35–4:20 — Demonstrate human review controls

Run:

```bash
uv run stakeholder-alignment-agent --repo . issue-review \
  --run-id RUN-LIVE-DEMO-001
```

Show the one-use nonce and the artifact and analysis digests. Explain that a
review command must return those exact values and a named actor. A stale digest
or reused nonce fails closed.

For a fast public demonstration, open the committed
`examples/decision-command.json` instead of manually typing all approval records.

## 4:20–4:45 — Show the human-confirmed result

Open `examples/human-confirmed-alignment-packet.md`. Point to:

- analysis status `CONFIRMED`;
- outcome `CONDITIONAL_GO`;
- human-selected `OPT-B`;
- sponsor ownership;
- five explicit scoped approvals;
- three open conditions;
- exact artifact and analysis digests.

State clearly that the demonstration packet was deterministically generated from
a human-authored decision command.

## 4:45–5:00 — Close with the proof

Open the six-branch table and the evaluation result. Close with:

> This repository demonstrates the full senior-BSA path: frame the decision,
> freeze evidence, map stakeholder claims, expose conflicts and dependencies,
> assess options, separate authority, bind human decisions, and test the failure
> paths. AI proposes. Controls verify. Humans decide.
