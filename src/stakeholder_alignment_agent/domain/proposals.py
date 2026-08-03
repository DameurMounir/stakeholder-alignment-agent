from __future__ import annotations

from pydantic import Field, model_validator

from .enums import IssueType, OptionImpact, Severity
from .models import Identifier, StrictModel, TopicIdentifier


class ProviderIssueProposal(StrictModel):
    id: Identifier
    topic_id: TopicIdentifier
    type: IssueType
    severity: Severity
    summary: str = Field(min_length=1, max_length=1000)
    decision_question: str = Field(min_length=1, max_length=1000)
    statement_ids: tuple[Identifier, ...] = Field(min_length=1)


class ProviderOptionImpact(StrictModel):
    issue_id: Identifier
    impact: OptionImpact
    explanation: str = Field(min_length=1, max_length=1000)


class ProviderDecisionOption(StrictModel):
    id: Identifier
    label: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=2000)
    impacts: tuple[ProviderOptionImpact, ...] = Field(min_length=1)
    conditions: tuple[str, ...] = ()


class ProviderApprovalRequirement(StrictModel):
    stakeholder_id: Identifier
    authority_scope: str = Field(min_length=1, max_length=160)
    statement_ids: tuple[Identifier, ...] = Field(min_length=1)


class ProviderAnalysisProposal(StrictModel):
    schema_version: str = "1.0.0"
    case_id: Identifier
    issues: tuple[ProviderIssueProposal, ...]
    options: tuple[ProviderDecisionOption, ...]
    approval_requirements: tuple[ProviderApprovalRequirement, ...]

    @model_validator(mode="after")
    def validate_local_identifiers(self) -> "ProviderAnalysisProposal":
        issue_ids = [item.id for item in self.issues]
        option_ids = [item.id for item in self.options]
        if len(issue_ids) != len(set(issue_ids)):
            raise ValueError("provider issue ids must be unique")
        if len(option_ids) != len(set(option_ids)):
            raise ValueError("provider option ids must be unique")
        known = set(issue_ids)
        for option in self.options:
            impacts = [item.issue_id for item in option.impacts]
            if len(impacts) != len(set(impacts)):
                raise ValueError(f"duplicate issue impact in {option.id}")
            if set(impacts) != known:
                raise ValueError(f"{option.id} must assess every proposed issue")
        return self
