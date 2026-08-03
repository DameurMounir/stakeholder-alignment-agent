from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from stakeholder_alignment_agent.domain.enums import AnalysisStatus
from stakeholder_alignment_agent.domain.models import (
    AlignmentAnalysis,
    AlignmentIssue,
    ApprovalRequirement,
    CasePack,
    DecisionOption,
    OptionIssueImpact,
)
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository


class RuleConfigurationError(ValueError):
    """Raised when transparent rule configuration is internally inconsistent."""


def _load_config(repo_root: Path) -> dict[str, Any]:
    path = (repo_root / "config" / "rule-baseline.json").resolve()
    config_root = (repo_root / "config").resolve()
    if config_root not in path.parents or not path.is_file() or path.is_symlink():
        raise RuleConfigurationError("invalid rule configuration path")
    return json.loads(path.read_text(encoding="utf-8"))


def build_rule_analysis(
    *, repo_root: Path, pack: CasePack, run_id: str, created_at: datetime | None = None
) -> AlignmentAnalysis:
    config = _load_config(repo_root)
    if config["case_id"] != pack.case_id:
        raise RuleConfigurationError("rule configuration case mismatch")
    statements = {item.id: item for item in pack.statements}
    repository = CaseRepository(repo_root)

    issues: list[AlignmentIssue] = []
    for item in config["issues"]:
        try:
            citations = tuple(
                repository.citation_for(statements[sid])
                for sid in item["statement_ids"]
            )
        except KeyError as exc:
            raise RuleConfigurationError(f"unknown statement in issue: {exc.args[0]}") from exc
        issues.append(
            AlignmentIssue(
                id=item["id"],
                topic_id=item["topic_id"],
                type=item["type"],
                severity=item["severity"],
                summary=item["summary"],
                decision_question=item["decision_question"],
                citations=citations,
            )
        )

    options = tuple(
        DecisionOption(
            id=item["id"],
            label=item["label"],
            description=item["description"],
            conditions=tuple(item["conditions"]),
            impacts=tuple(
                OptionIssueImpact(issue_id=issue_id, impact=value[0], explanation=value[1])
                for issue_id, value in item["impacts"].items()
            ),
        )
        for item in config["options"]
    )

    approvals = tuple(
        ApprovalRequirement(
            stakeholder_id=item["stakeholder_id"],
            authority_scope=item["authority_scope"],
            evidence_statement_ids=tuple(item["statement_ids"]),
        )
        for item in config["approval_requirements"]
    )

    return AlignmentAnalysis(
        run_id=run_id,
        case_id=pack.case_id,
        artifact_digest=pack.artifact_digest,
        status=AnalysisStatus.AWAITING_HUMAN_REVIEW,
        created_at=created_at or datetime.now(UTC),
        issues=tuple(issues),
        options=options,
        approval_requirements=approvals,
        limitations=(
            "The rule baseline is transparently tuned to this frozen synthetic case.",
            "Issue labels are decision-support hypotheses, not stakeholder intent or "
            "sentiment scores.",
            "Options are compared but not ranked or recommended.",
            "Only named humans may confirm analysis, grant approvals, or record a decision.",
        ),
    )
