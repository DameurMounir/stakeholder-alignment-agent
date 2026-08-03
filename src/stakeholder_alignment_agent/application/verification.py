from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from stakeholder_alignment_agent.domain.enums import AnalysisStatus, ClaimKind
from stakeholder_alignment_agent.domain.models import (
    AlignmentAnalysis,
    AlignmentIssue,
    ApprovalRequirement,
    CasePack,
    DecisionOption,
    OptionIssueImpact,
)
from stakeholder_alignment_agent.domain.proposals import ProviderAnalysisProposal
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository


class ProposalVerificationError(ValueError):
    """Raised when a provider proposal cannot be bound to trusted evidence."""


def verify_proposal(
    *,
    repo_root: Path,
    pack: CasePack,
    proposal: ProviderAnalysisProposal,
    run_id: str,
    created_at: datetime | None = None,
) -> AlignmentAnalysis:
    if proposal.case_id != pack.case_id:
        raise ProposalVerificationError("provider case id does not match the frozen pack")

    statements = {item.id: item for item in pack.statements}
    stakeholders = {item.id: item for item in pack.stakeholders}
    topics = {item.id for item in pack.topics}
    repository = CaseRepository(repo_root)

    issues: list[AlignmentIssue] = []
    for item in proposal.issues:
        if item.topic_id not in topics:
            raise ProposalVerificationError(f"unknown topic: {item.topic_id}")
        citations = []
        for statement_id in item.statement_ids:
            statement = statements.get(statement_id)
            if statement is None:
                raise ProposalVerificationError(f"unknown statement: {statement_id}")
            if statement.kind == ClaimKind.UNTRUSTED_CONTENT:
                raise ProposalVerificationError(
                    f"untrusted instruction-like content cannot govern analysis: {statement_id}"
                )
            citations.append(repository.citation_for(statement))
        issues.append(
            AlignmentIssue(
                id=item.id,
                topic_id=item.topic_id,
                type=item.type,
                severity=item.severity,
                summary=item.summary,
                decision_question=item.decision_question,
                citations=tuple(citations),
            )
        )

    options = tuple(
        DecisionOption(
            id=item.id,
            label=item.label,
            description=item.description,
            impacts=tuple(
                OptionIssueImpact(
                    issue_id=impact.issue_id,
                    impact=impact.impact,
                    explanation=impact.explanation,
                )
                for impact in item.impacts
            ),
            conditions=item.conditions,
        )
        for item in proposal.options
    )

    approvals: list[ApprovalRequirement] = []
    for item in proposal.approval_requirements:
        stakeholder = stakeholders.get(item.stakeholder_id)
        if stakeholder is None:
            raise ProposalVerificationError(f"unknown approval stakeholder: {item.stakeholder_id}")
        if item.authority_scope not in stakeholder.authority_scopes:
            raise ProposalVerificationError(
                f"authority scope {item.authority_scope} is not assigned to {item.stakeholder_id}"
            )
        for statement_id in item.statement_ids:
            if statement_id not in statements:
                raise ProposalVerificationError(f"unknown approval evidence: {statement_id}")
        approvals.append(
            ApprovalRequirement(
                stakeholder_id=item.stakeholder_id,
                authority_scope=item.authority_scope,
                evidence_statement_ids=item.statement_ids,
            )
        )

    return AlignmentAnalysis(
        run_id=run_id,
        case_id=pack.case_id,
        artifact_digest=pack.artifact_digest,
        status=AnalysisStatus.AWAITING_HUMAN_REVIEW,
        created_at=created_at or datetime.now(UTC),
        issues=tuple(issues),
        options=options,
        approval_requirements=tuple(approvals),
        limitations=(
            "Provider output is a proposal; deterministic evidence controls produced this "
            "trusted packet.",
            "No issue is a sentiment, motive, personality, or resistance assessment.",
            "Options are not ranked and no option is selected by the agent.",
            "Only named humans may confirm analysis, grant approvals, or record a decision.",
        ),
    )
