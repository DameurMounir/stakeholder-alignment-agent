from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.review_service import ReviewService
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.review import ReviewCommand
from stakeholder_alignment_agent.infrastructure.ledger import (
    ReplayError,
    SQLiteLedger,
    StaleReviewError,
)

ROOT = Path(__file__).resolve().parents[1]


def make_run(tmp_path: Path, run_id: str = "RUN-LEDGER-001"):
    ledger = SQLiteLedger(tmp_path / "ledger.sqlite3")
    analysis = AlignmentService(ROOT).analyze(provider=RuleProvider(ROOT), run_id=run_id)
    digest = ledger.save_analysis(analysis)
    return ledger, analysis, digest


def test_confirm_review_is_digest_bound_and_hash_chained(tmp_path: Path) -> None:
    ledger, analysis, digest = make_run(tmp_path)
    token = ledger.issue_review_token(
        analysis.run_id,
        nonce="nonce-for-review-00000001",
        issued_at=datetime(2026, 9, 18, 13, tzinfo=UTC),
    )
    command = ReviewCommand(
        run_id=analysis.run_id,
        action="CONFIRM",
        actor_id="USR-REVIEWER-001",
        comment="Confirmed against exact synthetic evidence.",
        nonce=token.nonce,
        artifact_digest=analysis.artifact_digest,
        analysis_digest=digest,
    )
    status = ReviewService(ROOT, ledger).review(command)
    assert status == "CONFIRMED"
    assert ledger.verify_event_chain() == 2
    with pytest.raises(ReplayError):
        ReviewService(ROOT, ledger).review(command)


def test_stale_analysis_digest_is_rejected_without_consuming_token(tmp_path: Path) -> None:
    ledger, analysis, _ = make_run(tmp_path, "RUN-LEDGER-002")
    token = ledger.issue_review_token(analysis.run_id, nonce="nonce-for-review-00000002")
    command = ReviewCommand(
        run_id=analysis.run_id,
        action="CONFIRM",
        actor_id="USR-REVIEWER-001",
        comment="Attempt with stale digest.",
        nonce=token.nonce,
        artifact_digest=analysis.artifact_digest,
        analysis_digest="0" * 64,
    )
    with pytest.raises(StaleReviewError):
        ReviewService(ROOT, ledger).review(command)
