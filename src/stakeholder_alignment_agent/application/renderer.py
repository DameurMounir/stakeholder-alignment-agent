from __future__ import annotations

import json

from stakeholder_alignment_agent.domain.enums import AnalysisStatus
from stakeholder_alignment_agent.domain.models import AlignmentAnalysis
from stakeholder_alignment_agent.domain.review import DecisionRecord


class ExportNotAllowed(ValueError):
    """Raised when an unconfirmed analysis is requested as an approved packet."""


def render_json(
    analysis: AlignmentAnalysis,
    *,
    status: AnalysisStatus,
    analysis_digest: str,
    decision: DecisionRecord | None,
) -> str:
    """Render a machine-readable packet after named human confirmation."""
    if status != AnalysisStatus.CONFIRMED:
        raise ExportNotAllowed("analysis must be human-confirmed before export")
    payload = {
        "packet_type": "HUMAN_CONFIRMED_ALIGNMENT_PACKET",
        "review_status": status.value,
        "analysis_digest": analysis_digest,
        "analysis": analysis.model_dump(mode="json"),
        "business_decision": None if decision is None else decision.model_dump(mode="json"),
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_markdown(
    analysis: AlignmentAnalysis,
    *,
    status: AnalysisStatus,
    analysis_digest: str,
    decision: DecisionRecord | None,
) -> str:
    """Render a source-linked review packet without implying automated approval."""
    if status != AnalysisStatus.CONFIRMED:
        raise ExportNotAllowed("analysis must be human-confirmed before export")
    lines = [
        "# Human-confirmed stakeholder alignment packet",
        "",
        f"- Run: `{analysis.run_id}`",
        f"- Case: `{analysis.case_id}`",
        f"- Artifact SHA-256: `{analysis.artifact_digest}`",
        f"- Analysis SHA-256: `{analysis_digest}`",
        "- Analysis status: `CONFIRMED`",
        f"- Business decision: `{'NOT_RECORDED' if decision is None else decision.outcome.value}`",
        "",
        "> Confirmation means a named human reviewed this analysis. "
        "It is not itself a go/no-go decision.",
        "",
        "## Alignment issues",
        "",
    ]
    for issue in analysis.issues:
        lines.extend(
            [
                f"### {issue.id} — {issue.type.value} / {issue.severity.value}",
                "",
                issue.summary,
                "",
                f"**Decision question:** {issue.decision_question}",
                "",
                "**Evidence**",
                "",
            ]
        )
        for citation in issue.citations:
            lines.extend(
                [
                    f"- `{citation.statement_id}` — `{citation.source_path}`",
                    f"  > {citation.exact_quote}",
                ]
            )
        lines.append("")

    lines.extend(["## Decision options — not ranked", ""])
    for option in analysis.options:
        lines.extend([f"### {option.id} — {option.label}", "", option.description, ""])
        if option.conditions:
            lines.append("Conditions:")
            lines.extend(f"- {condition}" for condition in option.conditions)
            lines.append("")
        lines.extend(
            f"- `{impact.issue_id}`: **{impact.impact.value}** — {impact.explanation}"
            for impact in option.impacts
        )
        lines.append("")

    lines.extend(["## Mandatory scoped approvals", ""])
    for approval in analysis.approval_requirements:
        lines.append(f"- `{approval.stakeholder_id}` — `{approval.authority_scope}`")
    lines.append("")

    if decision is not None:
        lines.extend(
            [
                "## Human decision record",
                "",
                f"- Decision ID: `{decision.decision_id}`",
                f"- Owner: `{decision.decision_owner_id}`",
                f"- Outcome: `{decision.outcome.value}`",
                f"- Selected option: `{decision.selected_option_id or 'NONE'}`",
                "",
                f"**Rationale:** {decision.rationale}",
                "",
            ]
        )

    lines.extend(["## Limitations", ""])
    lines.extend(f"- {item}" for item in analysis.limitations)
    return "\n".join(lines) + "\n"
