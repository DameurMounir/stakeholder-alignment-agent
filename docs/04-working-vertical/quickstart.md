# Working vertical quick start

The default demonstration is local, provider-free, and uses only committed
synthetic evidence.

```bash
uv sync --all-extras --group dev
uv run stakeholder-alignment-agent --repo . validate
uv run stakeholder-alignment-agent --repo . analyze --provider rule --run-id RUN-DEMO-001
uv run stakeholder-alignment-agent --repo . show --run-id RUN-DEMO-001
uv run stakeholder-alignment-agent --repo . issue-review --run-id RUN-DEMO-001
```

The token response contains a nonce, artifact digest, and analysis digest. A
named reviewer must copy those exact values into the review command:

```bash
uv run stakeholder-alignment-agent --repo . review \
  --run-id RUN-DEMO-001 \
  --action CONFIRM \
  --actor-id USR-REVIEWER-001 \
  --comment "Confirmed for the synthetic demonstration." \
  --nonce '<one-use nonce>' \
  --artifact-digest '<artifact sha256>' \
  --analysis-digest '<analysis sha256>'

uv run stakeholder-alignment-agent --repo . export \
  --run-id RUN-DEMO-001 --format markdown
```

Confirmation approves the analysis packet only. It does not select an option or
record a go/no-go decision. A separate `record-decision` command accepts a human-
authored JSON record with the sponsor identity and every mandatory scoped
approval.

## Local decision room

```bash
uv run streamlit run src/stakeholder_alignment_agent/presentation/streamlit_app.py
```

The interface intentionally shows evidence, issues, option trade-offs, and
authority boundaries without an automated recommendation button.
