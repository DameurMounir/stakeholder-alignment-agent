# Evaluation evidence

`results/rule-baseline.*` is regenerated from the frozen fictional case and its
evaluator-only answer key. `results/openai-adapter.*` intentionally records
`NOT_RUN`; no live-provider score is claimed.

Reproduce the committed artifacts with:

```bash
uv run python scripts/evaluate_rule_baseline.py
uv run python scripts/build_openai_result.py
git diff --exit-code -- evaluation/results
```
