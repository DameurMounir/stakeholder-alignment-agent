from __future__ import annotations

from pathlib import Path

import pytest

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.review_service import (
    DecisionValidationError,
    ReviewService,
)
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.review import DecisionCommand, ReviewCommand
from stakeholder_alignment_agent.infrastructure.ledger import SQLiteLedger

ROOT = Path(__file__).resolve().parents[1]


def confirmed_run(tmp_path: Path):
    ledger = SQLiteLedger(tmp_path / "decision.sqlite3")
    analysis = AlignmentService(ROOT).analyze(
        provider=RuleProvider(ROOT), run_id="RUN-DECISION-001"
    )
    digest = ledger.save_analysis(analysis)
    token = ledger.issue_review_token(analysis.run_id, nonce="nonce-for-decision-000001")
    ReviewService(ROOT, ledger).review(
        ReviewCommand(
            run_id=analysis.run_id,
            action="CONFIRM",
            actor_id="USR-REVIEWER-001",
            comment="Analysis confirmed.",
            nonce=token.nonce,
            artifact_digest=analysis.artifact_digest,
            analysis_digest=digest,
        )
    )
    return ledger, analysis


def approvals(analysis):
    return [
        {
            "stakeholder_id": item.stakeholder_id,
            "authority_scope": item.authority_scope,
            "approver_id": f"USR-{item.stakeholder_id}",
            "outcome": "APPROVED",
            "comment": "Approved for this synthetic decision.",
        }
        for item in analysis.approval_requirements
    ]


def test_go_decision_requires_exact_approval_coverage(tmp_path: Path) -> None:
    ledger, analysis = confirmed_run(tmp_path)
    incomplete = approvals(analysis)[:-1]
    command = DecisionCommand(
        run_id=analysis.run_id,
        decision_owner_id="STK-SPONSOR",
        outcome="GO",
        selected_option_id="OPT-B",
        rationale="Use the controlled pilot.",
        approvals=incomplete,
    )
    with pytest.raises(DecisionValidationError, match="coverage mismatch"):
        ReviewService(ROOT, ledger).record_decision(command)


def test_human_sponsor_can_record_go_with_all_scoped_approvals(tmp_path: Path) -> None:
    ledger, analysis = confirmed_run(tmp_path)
    record = ReviewService(ROOT, ledger).record_decision(
        DecisionCommand(
            run_id=analysis.run_id,
            decision_owner_id="STK-SPONSOR",
            outcome="GO",
            selected_option_id="OPT-B",
            rationale="Use the controlled pilot and monitor promotion conditions.",
            approvals=approvals(analysis),
        )
    )
    assert record.selected_option_id == "OPT-B"
    assert ledger.load_decision(analysis.run_id) is not None
    assert ledger.verify_event_chain() == 3


def test_go_rejects_conditional_mandatory_approval(tmp_path: Path) -> None:
    ledger, analysis = confirmed_run(tmp_path)
    records = approvals(analysis)
    records[0] = {
        **records[0],
        "outcome": "CONDITIONAL",
        "conditions": ["Close the legal condition before traffic."],
    }
    command = DecisionCommand(
        run_id=analysis.run_id,
        decision_owner_id="STK-SPONSOR",
        outcome="GO",
        selected_option_id="OPT-B",
        rationale="Unconditional go cannot contain conditional approval.",
        approvals=records,
    )
    with pytest.raises(DecisionValidationError, match="unconditional approvals"):
        ReviewService(ROOT, ledger).record_decision(command)


def test_unknown_selected_option_is_rejected(tmp_path: Path) -> None:
    ledger, analysis = confirmed_run(tmp_path)
    command = DecisionCommand(
        run_id=analysis.run_id,
        decision_owner_id="STK-SPONSOR",
        outcome="GO",
        selected_option_id="OPT-UNKNOWN",
        rationale="Unknown options cannot be selected.",
        approvals=approvals(analysis),
    )
    with pytest.raises(DecisionValidationError, match="not part"):
        ReviewService(ROOT, ledger).record_decision(command)
