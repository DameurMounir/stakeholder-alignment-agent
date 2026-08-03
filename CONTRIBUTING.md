# Contributing

Contributions must preserve the project's evidence and human-authority
boundaries. Use fictional data only. Do not add stakeholder scoring, sentiment
profiles, hidden-motive inference, automated persuasion, silent-consent logic,
option ranking, automated approval or external side effects.

Before opening a pull request, run:

```bash
uv lock
uv sync --all-extras --group dev
uv run ruff check .
uv run mypy src scripts
uv run pytest -q --cov=stakeholder_alignment_agent --cov-branch --cov-fail-under=90
uv run python scripts/verify_case.py
uv run python scripts/export_schemas.py
uv run python scripts/build_fixture.py
uv run python scripts/evaluate_rule_baseline.py
uv run python scripts/build_openai_result.py
uv run python scripts/build_demo_packet.py
uv run python scripts/scan_public_boundary.py
uv run python scripts/scan_public_boundary.py --history
```

Explain the business-analysis value, authority impact, evidence impact and test
evidence in the pull request.
