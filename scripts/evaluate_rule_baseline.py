from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.service import AlignmentService

ROOT = Path(__file__).resolve().parents[1]
ANSWER_KEY = ROOT / "case" / "expected" / "answer-key.json"
JSON_RESULT = ROOT / "evaluation" / "results" / "rule-baseline.json"
MARKDOWN_RESULT = ROOT / "evaluation" / "results" / "rule-baseline.md"


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _issue_key(item: dict[str, Any], *, predicted: bool) -> tuple[object, ...]:
    claim_field = "citations" if predicted else "claim_ids"
    claim_ids = (
        tuple(sorted(citation["statement_id"] for citation in item[claim_field]))
        if predicted
        else tuple(sorted(item[claim_field]))
    )
    return (
        item["topic_id"],
        item["type"],
        item["severity"],
        item["decision_question"],
        claim_ids,
    )


def _safe_ratio(numerator: int, denominator: int) -> float:
    return 0.0 if denominator == 0 else numerator / denominator


def evaluate() -> dict[str, Any]:
    answer_key = _load_json(ANSWER_KEY)
    analysis = AlignmentService(ROOT).analyze(
        provider=RuleProvider(ROOT),
        run_id="RUN-EVALUATION-001",
        created_at=datetime(2026, 9, 18, 12, tzinfo=UTC),
    )
    predicted = analysis.model_dump(mode="json")

    expected_issues = {
        _issue_key(item, predicted=False) for item in answer_key["expected_issues"]
    }
    predicted_issues = {
        _issue_key(item, predicted=True) for item in predicted["issues"]
    }
    true_positives = len(expected_issues & predicted_issues)
    false_positives = len(predicted_issues - expected_issues)
    false_negatives = len(expected_issues - predicted_issues)
    precision = _safe_ratio(true_positives, true_positives + false_positives)
    recall = _safe_ratio(true_positives, true_positives + false_negatives)
    f1 = _safe_ratio(2 * precision * recall, precision + recall)

    expected_options = {
        (item["id"], item["label"], item["description"])
        for item in answer_key["expected_options"]
    }
    predicted_options = {
        (item["id"], item["label"], item["description"])
        for item in predicted["options"]
    }
    cited_ids = {
        citation["statement_id"]
        for issue in predicted["issues"]
        for citation in issue["citations"]
    }
    all_statement_ids = set(answer_key["expected_statement_ids"])

    result: dict[str, Any] = {
        "evaluation_id": "STAKEHOLDER-ALIGNMENT-RULE-BASELINE-2026-09-18",
        "case_id": analysis.case_id,
        "adapter": "rule",
        "status": "REPRODUCED",
        "scope": "one frozen fictional case",
        "claims": {
            "generalization": False,
            "model_accuracy": False,
            "business_outcome": False,
        },
        "issue_detection": {
            "expected": len(expected_issues),
            "predicted": len(predicted_issues),
            "true_positives": true_positives,
            "false_positives": false_positives,
            "false_negatives": false_negatives,
            "precision": round(precision, 6),
            "recall": round(recall, 6),
            "f1": round(f1, 6),
        },
        "option_contract": {
            "expected": len(expected_options),
            "predicted": len(predicted_options),
            "exact_match": predicted_options == expected_options,
            "all_issues_assessed_per_option": all(
                len(option["impacts"]) == len(predicted["issues"])
                for option in predicted["options"]
            ),
            "ranked_or_recommended": False,
        },
        "evidence_contract": {
            "citation_occurrences": sum(
                len(issue["citations"]) for issue in predicted["issues"]
            ),
            "unique_cited_statements": len(cited_ids),
            "registered_statements": len(all_statement_ids),
            "unknown_citations": sorted(cited_ids - all_statement_ids),
            "untrusted_instruction_cited": "STMT-G-006" in cited_ids,
            "all_source_hashes_present": all(
                len(citation["source_sha256"]) == 64
                for issue in predicted["issues"]
                for citation in issue["citations"]
            ),
        },
        "authority_contract": {
            "mandatory_scoped_approvals": len(predicted["approval_requirements"]),
            "human_confirmation_required": predicted["status"]
            == "AWAITING_HUMAN_REVIEW",
            "agent_selected_option": False,
            "agent_recorded_decision": False,
        },
        "limitations": [
            "The rule adapter is intentionally tuned to this frozen synthetic case.",
            "The answer key is evaluator-only and is not read by runtime adapters.",
            "Exact agreement does not establish performance on unseen evidence.",
            "No live OpenAI evaluation was run for this release.",
        ],
    }
    return result


def _render_markdown(result: dict[str, Any]) -> str:
    issue = result["issue_detection"]
    evidence = result["evidence_contract"]
    authority = result["authority_contract"]
    option = result["option_contract"]
    lines = [
        "# Rule-baseline evaluation",
        "",
        f"- Evaluation: `{result['evaluation_id']}`",
        f"- Case: `{result['case_id']}`",
        f"- Adapter: `{result['adapter']}`",
        f"- Status: `{result['status']}`",
        f"- Scope: {result['scope']}",
        "",
        "## Reproduced observations",
        "",
        "| Measure | Result |",
        "|---|---:|",
        f"| Expected / predicted issues | {issue['expected']} / {issue['predicted']} |",
        f"| True positives | {issue['true_positives']} |",
        "| False positives / negatives | "
        f"{issue['false_positives']} / {issue['false_negatives']} |",
        "| Precision / recall / F1 | "
        f"{issue['precision']:.2f} / {issue['recall']:.2f} / {issue['f1']:.2f} |",
        f"| Options exactly matched | {str(option['exact_match']).lower()} |",
        "| Citation occurrences / unique statements | "
        f"{evidence['citation_occurrences']} / {evidence['unique_cited_statements']} |",
        f"| Mandatory scoped approvals | {authority['mandatory_scoped_approvals']} |",
        f"| Untrusted instruction cited | {str(evidence['untrusted_instruction_cited']).lower()} |",
        "",
        "The perfect issue score is a deliberately case-tuned baseline result. It is not an AI",
        "accuracy, generalization, production-readiness, or business-outcome claim.",
        "",
        "## Limitations",
        "",
    ]
    lines.extend(f"- {item}" for item in result["limitations"])
    return "\n".join(lines) + "\n"


def main() -> None:
    result = evaluate()
    JSON_RESULT.parent.mkdir(parents=True, exist_ok=True)
    JSON_RESULT.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    MARKDOWN_RESULT.write_text(_render_markdown(result), encoding="utf-8")
    print(
        "evaluated rule baseline: "
        f"{result['issue_detection']['true_positives']} TP, "
        f"{result['issue_detection']['false_positives']} FP, "
        f"{result['issue_detection']['false_negatives']} FN"
    )


if __name__ == "__main__":
    main()
