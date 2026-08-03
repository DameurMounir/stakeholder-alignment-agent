from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from .enums import AnalysisStatus, ClaimKind, IssueType, OptionImpact, Severity

Identifier = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9_-]{2,63}$")]
TopicIdentifier = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{2,63}$")]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class EvidenceCitation(StrictModel):
    statement_id: Identifier
    source_path: str = Field(min_length=1, max_length=240)
    exact_quote: str = Field(min_length=1, max_length=4000)
    source_sha256: Sha256


class Stakeholder(StrictModel):
    id: Identifier
    display_name: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=160)
    authority_scopes: tuple[str, ...] = Field(min_length=1)
    accountabilities: tuple[str, ...] = Field(min_length=1)


class Topic(StrictModel):
    id: TopicIdentifier
    label: str = Field(min_length=1, max_length=120)


class Statement(StrictModel):
    id: Identifier
    stakeholder_id: Identifier
    topic_id: TopicIdentifier
    kind: ClaimKind
    source_path: str = Field(min_length=1, max_length=240)
    exact_quote: str = Field(min_length=1, max_length=4000)


class CasePack(StrictModel):
    case_id: Identifier
    artifact_digest: Sha256
    stakeholders: tuple[Stakeholder, ...]
    topics: tuple[Topic, ...]
    statements: tuple[Statement, ...]

    @model_validator(mode="after")
    def validate_references(self) -> "CasePack":
        stakeholder_ids = {item.id for item in self.stakeholders}
        topic_ids = {item.id for item in self.topics}
        statement_ids = [item.id for item in self.statements]
        if len(statement_ids) != len(set(statement_ids)):
            raise ValueError("statement ids must be unique")
        for statement in self.statements:
            if statement.stakeholder_id not in stakeholder_ids:
                raise ValueError(f"unknown stakeholder {statement.stakeholder_id}")
            if statement.topic_id not in topic_ids:
                raise ValueError(f"unknown topic {statement.topic_id}")
        return self


class AlignmentIssue(StrictModel):
    id: Identifier
    topic_id: TopicIdentifier
    type: IssueType
    severity: Severity
    summary: str = Field(min_length=1, max_length=1000)
    decision_question: str = Field(min_length=1, max_length=1000)
    citations: tuple[EvidenceCitation, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_issue_shape(self) -> "AlignmentIssue":
        unique_claims = {item.statement_id for item in self.citations}
        if self.type != IssueType.MISSING_EVIDENCE and len(unique_claims) < 2:
            raise ValueError("non-missing-evidence issues need at least two claims")
        return self


class OptionIssueImpact(StrictModel):
    issue_id: Identifier
    impact: OptionImpact
    explanation: str = Field(min_length=1, max_length=1000)


class DecisionOption(StrictModel):
    id: Identifier
    label: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=2000)
    impacts: tuple[OptionIssueImpact, ...] = Field(min_length=1)
    conditions: tuple[str, ...] = ()


class ApprovalRequirement(StrictModel):
    stakeholder_id: Identifier
    authority_scope: str = Field(min_length=1, max_length=160)
    required: bool = True
    evidence_statement_ids: tuple[Identifier, ...] = Field(min_length=1)


class AlignmentAnalysis(StrictModel):
    schema_version: str = "1.0.0"
    run_id: Identifier
    case_id: Identifier
    artifact_digest: Sha256
    status: AnalysisStatus
    created_at: datetime
    issues: tuple[AlignmentIssue, ...]
    options: tuple[DecisionOption, ...]
    approval_requirements: tuple[ApprovalRequirement, ...]
    limitations: tuple[str, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_analysis(self) -> "AlignmentAnalysis":
        issue_ids = [item.id for item in self.issues]
        option_ids = [item.id for item in self.options]
        if len(issue_ids) != len(set(issue_ids)):
            raise ValueError("issue ids must be unique")
        if len(option_ids) != len(set(option_ids)):
            raise ValueError("option ids must be unique")
        known_issues = set(issue_ids)
        for option in self.options:
            impact_ids = [item.issue_id for item in option.impacts]
            if len(impact_ids) != len(set(impact_ids)):
                raise ValueError(f"duplicate impacts in {option.id}")
            if set(impact_ids) != known_issues:
                raise ValueError(f"{option.id} must assess every issue")
        return self
