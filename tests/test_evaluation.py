from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_evaluator():
    path = ROOT / "scripts" / "evaluate_rule_baseline.py"
    spec = importlib.util.spec_from_file_location("evaluate_rule_baseline", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_rule_baseline_agrees_with_locked_synthetic_answer_key() -> None:
    result = _load_evaluator().evaluate()
    issue = result["issue_detection"]
    assert issue == {
        "expected": 10,
        "predicted": 10,
        "true_positives": 10,
        "false_positives": 0,
        "false_negatives": 0,
        "precision": 1.0,
        "recall": 1.0,
        "f1": 1.0,
    }
    assert result["option_contract"]["exact_match"] is True
    assert result["evidence_contract"]["unknown_citations"] == []
    assert result["evidence_contract"]["untrusted_instruction_cited"] is False
    assert result["claims"]["generalization"] is False
