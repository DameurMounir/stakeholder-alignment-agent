from __future__ import annotations

from datetime import datetime

from pydantic import Field, model_validator

from .enums import ApprovalOutcome, DecisionOutcome, ReviewAction
from .models import Identifier, Sha256, StrictModel


class ReviewToken(StrictModel):
    run_id: Identifier
    nonce: str = Field(min_length=16, max_length=200)
    artifact_digest: Sha256
    analysis_digest: Sha256
    issued_at: datetime


class ReviewCommand(StrictModel):
    run_id: Identifier
    action: ReviewAction
    actor_id: Identifier
    comment: str = Field(min_length=1, max_length=2000)
    nonce: str = Field(min_length=16, max_length=200)
    artifact_digest: Sha256
    analysis_digest: Sha256


class ApprovalRecord(StrictModel):
    stakeholder_id: Identifier
    authority_scope: str = Field(min_length=1, max_length=160)
    approver_id: Identifier
    outcome: ApprovalOutcome
    comment: str = Field(min_length=1, max_length=2000)
    conditions: tuple[str, ...] = ()

    @model_validator(mode="after")
    def conditional_needs_conditions(self) -> "ApprovalRecord":
        if self.outcome == ApprovalOutcome.CONDITIONAL and not self.conditions:
            raise ValueError("conditional approval requires conditions")
        return self


class DecisionCommand(StrictModel):
    run_id: Identifier
    decision_owner_id: Identifier
    outcome: DecisionOutcome
    selected_option_id: Identifier | None = None
    rationale: str = Field(min_length=1, max_length=4000)
    open_conditions: tuple[str, ...] = ()
    approvals: tuple[ApprovalRecord, ...] = ()

    @model_validator(mode="after")
    def validate_outcome_shape(self) -> "DecisionCommand":
        approval_keys = [
            (item.stakeholder_id, item.authority_scope) for item in self.approvals
        ]
        if len(approval_keys) != len(set(approval_keys)):
            raise ValueError("approval records must be unique by stakeholder and authority scope")
        if self.outcome in {DecisionOutcome.GO, DecisionOutcome.CONDITIONAL_GO}:
            if self.selected_option_id is None:
                raise ValueError("go decisions require a human-selected option")
            if not self.approvals:
                raise ValueError("go decisions require explicit scoped approvals")
        if self.outcome == DecisionOutcome.CONDITIONAL_GO and not self.open_conditions:
            raise ValueError("conditional go requires open conditions")
        return self


class DecisionRecord(StrictModel):
    decision_id: Identifier
    run_id: Identifier
    artifact_digest: Sha256
    analysis_digest: Sha256
    recorded_at: datetime
    decision_owner_id: Identifier
    outcome: DecisionOutcome
    selected_option_id: Identifier | None
    rationale: str
    open_conditions: tuple[str, ...]
    approvals: tuple[ApprovalRecord, ...]
