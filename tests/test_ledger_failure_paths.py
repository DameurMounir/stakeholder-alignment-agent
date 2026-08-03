from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.review import DecisionRecord, ReviewCommand
from stakeholder_alignment_agent.infrastructure.ledger import (
    LedgerError,
    ReplayError,
    SQLiteLedger,
    StaleReviewError,
)

ROOT = Path(__file__).resolve().parents[1]


def _analysis(run_id: str):
    return AlignmentService(ROOT).analyze(provider=RuleProvider(ROOT), run_id=run_id)


def _record(analysis, digest: str, **overrides: object) -> DecisionRecord:
    payload: dict[str, object] = {
        "decision_id": f"DECISION-{analysis.run_id}",
        "run_id": analysis.run_id,
        "artifact_digest": analysis.artifact_digest,
        "analysis_digest": digest,
        "recorded_at": datetime(2026, 9, 18, 14, tzinfo=UTC),
        "decision_owner_id": "STK-SPONSOR",
        "outcome": "NO_GO",
        "selected_option_id": None,
        "rationale": "The human owner paused the synthetic release.",
        "open_conditions": (),
        "approvals": (),
    }
    payload.update(overrides)
    return DecisionRecord.model_validate(payload)


def _confirm_direct(ledger: SQLiteLedger, analysis, digest: str) -> None:
    token = ledger.issue_review_token(
        analysis.run_id, nonce=f"nonce-{analysis.run_id}-failure-path"
    )
    ledger.apply_review(
        ReviewCommand(
            run_id=analysis.run_id,
            action="CONFIRM",
            actor_id="USR-REVIEWER-FAILURE",
            comment="Confirmed for ledger failure-path coverage.",
            nonce=token.nonce,
            artifact_digest=analysis.artifact_digest,
            analysis_digest=digest,
        )
    )


def test_duplicate_run_missing_run_and_analysis_digest_tamper(tmp_path: Path) -> None:
    ledger = SQLiteLedger(tmp_path / "analysis.sqlite3")
    analysis = _analysis("RUN-LEDGER-FAIL-001")
    ledger.save_analysis(analysis)
    with pytest.raises(LedgerError, match="already exists"):
        ledger.save_analysis(analysis)
    with pytest.raises(LedgerError, match="run not found"):
        ledger.load_analysis("RUN-MISSING-001")

    connection = sqlite3.connect(ledger.path)
    try:
        connection.execute(
            "UPDATE runs SET analysis_digest = ? WHERE run_id = ?",
            ("0" * 64, analysis.run_id),
        )
        connection.commit()
    finally:
        connection.close()
    with pytest.raises(LedgerError, match="stored analysis digest mismatch"):
        ledger.load_analysis(analysis.run_id)


def test_duplicate_unknown_and_post_review_tokens_are_rejected(tmp_path: Path) -> None:
    ledger = SQLiteLedger(tmp_path / "tokens.sqlite3")
    analysis = _analysis("RUN-LEDGER-FAIL-002")
    digest = ledger.save_analysis(analysis)
    nonce = "nonce-duplicate-token-000001"
    ledger.issue_review_token(analysis.run_id, nonce=nonce)
    with pytest.raises(ReplayError, match="already exists"):
        ledger.issue_review_token(analysis.run_id, nonce=nonce)

    with pytest.raises(ReplayError, match="unknown or already used"):
        ledger.apply_review(
            ReviewCommand(
                run_id=analysis.run_id,
                action="CONFIRM",
                actor_id="USR-REVIEWER-FAILURE",
                comment="Unknown nonce must fail.",
                nonce="nonce-unknown-review-000001",
                artifact_digest=analysis.artifact_digest,
                analysis_digest=digest,
            )
        )

    valid = ReviewCommand(
        run_id=analysis.run_id,
        action="CONFIRM",
        actor_id="USR-REVIEWER-FAILURE",
        comment="Consume the valid nonce.",
        nonce=nonce,
        artifact_digest=analysis.artifact_digest,
        analysis_digest=digest,
    )
    ledger.apply_review(valid)
    with pytest.raises(LedgerError, match="not awaiting review"):
        ledger.issue_review_token(analysis.run_id)


def test_review_for_unknown_run_is_rejected(tmp_path: Path) -> None:
    ledger = SQLiteLedger(tmp_path / "unknown.sqlite3")
    with pytest.raises(LedgerError, match="run not found"):
        ledger.apply_review(
            ReviewCommand(
                run_id="RUN-MISSING-REVIEW-001",
                action="CONFIRM",
                actor_id="USR-REVIEWER-FAILURE",
                comment="Unknown run must fail.",
                nonce="nonce-missing-run-review-0001",
                artifact_digest="a" * 64,
                analysis_digest="b" * 64,
            )
        )


def test_decision_state_digest_duplicate_and_load_integrity(tmp_path: Path) -> None:
    ledger = SQLiteLedger(tmp_path / "decision.sqlite3")
    analysis = _analysis("RUN-LEDGER-FAIL-003")
    digest = ledger.save_analysis(analysis)
    record = _record(analysis, digest)
    with pytest.raises(LedgerError, match="must be confirmed"):
        ledger.save_decision(record)

    _confirm_direct(ledger, analysis, digest)
    with pytest.raises(StaleReviewError, match="artifact digest"):
        ledger.save_decision(_record(analysis, digest, artifact_digest="0" * 64))
    with pytest.raises(StaleReviewError, match="analysis digest"):
        ledger.save_decision(_record(analysis, "1" * 64))

    ledger.save_decision(record)
    with pytest.raises(LedgerError, match="already exists"):
        ledger.save_decision(record)

    connection = sqlite3.connect(ledger.path)
    try:
        connection.execute(
            "UPDATE decisions SET decision_digest = ? WHERE run_id = ?",
            ("0" * 64, analysis.run_id),
        )
        connection.commit()
    finally:
        connection.close()
    with pytest.raises(LedgerError, match="stored decision digest mismatch"):
        ledger.load_decision(analysis.run_id)


def test_event_previous_hash_tamper_is_detected(tmp_path: Path) -> None:
    ledger = SQLiteLedger(tmp_path / "chain.sqlite3")
    analysis = _analysis("RUN-LEDGER-FAIL-004")
    digest = ledger.save_analysis(analysis)
    _confirm_direct(ledger, analysis, digest)
    connection = sqlite3.connect(ledger.path)
    try:
        connection.execute(
            "UPDATE events SET previous_hash = ? WHERE sequence = 2",
            ("f" * 64,),
        )
        connection.commit()
    finally:
        connection.close()
    with pytest.raises(LedgerError, match="previous-hash mismatch"):
        ledger.verify_event_chain()
