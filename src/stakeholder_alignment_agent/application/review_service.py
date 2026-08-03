from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from stakeholder_alignment_agent.domain.enums import ApprovalOutcome, DecisionOutcome
from stakeholder_alignment_agent.domain.review import (
    DecisionCommand,
    DecisionRecord,
    ReviewCommand,
    ReviewToken,
)
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository
from stakeholder_alignment_agent.infrastructure.ledger import SQLiteLedger, StaleReviewError


class DecisionValidationError(ValueError):
    """Raised when a human decision record does not satisfy governance contracts."""


class ReviewService:
    def __init__(self, repo_root: Path, ledger: SQLiteLedger) -> None:
        self._root = repo_root.resolve()
        self._ledger = ledger

    def issue_token(self, run_id: str, *, nonce: str | None = None) -> ReviewToken:
        return self._ledger.issue_review_token(run_id, nonce=nonce)

    def review(self, command: ReviewCommand) -> str:
        current = CaseRepository(self._root).load()
        if current.artifact_digest != command.artifact_digest:
            raise StaleReviewError("the frozen case changed after the token was issued")
        return self._ledger.apply_review(command).value

    def record_decision(
        self, command: DecisionCommand, *, recorded_at: datetime | None = None
    ) -> DecisionRecord:
        analysis, analysis_digest, _ = self._ledger.load_analysis(command.run_id)
        current = CaseRepository(self._root).load()
        if current.artifact_digest != analysis.artifact_digest:
            raise StaleReviewError("analysis is stale against the current case")
        if command.decision_owner_id != "STK-SPONSOR":
            raise DecisionValidationError(
                "only the recorded executive sponsor may own the final decision"
            )
        option_ids = {item.id for item in analysis.options}
        if command.selected_option_id is not None and command.selected_option_id not in option_ids:
            raise DecisionValidationError("selected option is not part of the confirmed analysis")

        if command.outcome in {DecisionOutcome.GO, DecisionOutcome.CONDITIONAL_GO}:
            required = {
                (item.stakeholder_id, item.authority_scope)
                for item in analysis.approval_requirements
                if item.required
            }
            supplied = {(item.stakeholder_id, item.authority_scope) for item in command.approvals}
            if supplied != required:
                missing = sorted(required - supplied)
                extra = sorted(supplied - required)
                raise DecisionValidationError(
                    f"approval coverage mismatch; missing={missing}, extra={extra}"
                )
            if any(item.outcome == ApprovalOutcome.REFUSED for item in command.approvals):
                raise DecisionValidationError(
                    "go decisions cannot contain a refused mandatory approval"
                )
            if command.outcome == DecisionOutcome.GO and any(
                item.outcome != ApprovalOutcome.APPROVED for item in command.approvals
            ):
                raise DecisionValidationError("unconditional go requires unconditional approvals")

        now = recorded_at or datetime.now(UTC)
        decision_id = f"DECISION-{command.run_id}"
        record = DecisionRecord(
            decision_id=decision_id,
            run_id=command.run_id,
            artifact_digest=analysis.artifact_digest,
            analysis_digest=analysis_digest,
            recorded_at=now,
            decision_owner_id=command.decision_owner_id,
            outcome=command.outcome,
            selected_option_id=command.selected_option_id,
            rationale=command.rationale,
            open_conditions=command.open_conditions,
            approvals=command.approvals,
        )
        self._ledger.save_decision(record)
        return record
