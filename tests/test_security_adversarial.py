from __future__ import annotations

import json
import shutil
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from pydantic import ValidationError

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.review_service import (
    DecisionValidationError,
    ReviewService,
)
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.review import DecisionCommand, ReviewCommand
from stakeholder_alignment_agent.infrastructure.case_repository import (
    CaseIntegrityError,
    CaseRepository,
)
from stakeholder_alignment_agent.infrastructure.ledger import (
    LedgerError,
    ReplayError,
    SQLiteLedger,
)

ROOT = Path(__file__).resolve().parents[1]


def _make_run(tmp_path: Path, run_id: str):
    ledger = SQLiteLedger(tmp_path / f"{run_id}.sqlite3")
    analysis = AlignmentService(ROOT).analyze(provider=RuleProvider(ROOT), run_id=run_id)
    digest = ledger.save_analysis(analysis)
    return ledger, analysis, digest


def _approved_records(analysis):
    return [
        {
            "stakeholder_id": item.stakeholder_id,
            "authority_scope": item.authority_scope,
            "approver_id": f"USR-{item.stakeholder_id}",
            "outcome": "APPROVED",
            "comment": "Approved for the bounded synthetic decision.",
        }
        for item in analysis.approval_requirements
    ]


def _confirm(ledger: SQLiteLedger, analysis, digest: str) -> None:
    token = ledger.issue_review_token(
        analysis.run_id, nonce=f"nonce-{analysis.run_id}-0000000001"
    )
    ReviewService(ROOT, ledger).review(
        ReviewCommand(
            run_id=analysis.run_id,
            action="CONFIRM",
            actor_id="USR-REVIEWER-001",
            comment="Human confirmation for the adversarial test.",
            nonce=token.nonce,
            artifact_digest=analysis.artifact_digest,
            analysis_digest=digest,
        )
    )


def test_manifest_tamper_is_detected(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "case", tmp_path / "case")
    source = tmp_path / "case" / "sources" / "01-sponsor-brief.md"
    source.write_text(source.read_text(encoding="utf-8") + "\ntampered\n", encoding="utf-8")
    with pytest.raises(CaseIntegrityError, match="manifest digest mismatch"):
        CaseRepository(tmp_path).load()


def test_symlinked_case_evidence_is_rejected(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "case", tmp_path / "case")
    target = tmp_path / "case" / "sources" / "01-sponsor-brief.md"
    replacement = tmp_path / "case" / "sources" / "replacement.md"
    replacement.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
    target.unlink()
    try:
        target.symlink_to(replacement.name)
    except OSError:
        pytest.skip("symlink creation is unavailable on this platform")
    with pytest.raises(CaseIntegrityError, match="symlink evidence"):
        CaseRepository(tmp_path).load()


def test_hash_chain_detects_event_payload_tamper(tmp_path: Path) -> None:
    ledger, _, _ = _make_run(tmp_path, "RUN-TAMPER-001")
    connection = sqlite3.connect(ledger.path)
    try:
        connection.execute(
            "UPDATE events SET payload_json = ? WHERE sequence = 1",
            (json.dumps({"tampered": True}),),
        )
        connection.commit()
    finally:
        connection.close()
    with pytest.raises(LedgerError, match="event hash mismatch"):
        ledger.verify_event_chain()


def test_same_review_nonce_cannot_win_twice_under_concurrency(tmp_path: Path) -> None:
    ledger, analysis, digest = _make_run(tmp_path, "RUN-RACE-001")
    token = ledger.issue_review_token(
        analysis.run_id, nonce="nonce-concurrent-review-000001"
    )
    command = ReviewCommand(
        run_id=analysis.run_id,
        action="CONFIRM",
        actor_id="USR-REVIEWER-001",
        comment="Concurrent human confirmation attempt.",
        nonce=token.nonce,
        artifact_digest=analysis.artifact_digest,
        analysis_digest=digest,
    )

    def invoke() -> str:
        try:
            return ReviewService(ROOT, ledger).review(command)
        except (ReplayError, LedgerError) as exc:
            return type(exc).__name__

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: invoke(), range(2)))
    assert results.count("CONFIRMED") == 1
    assert sorted(item for item in results if item != "CONFIRMED") in (
        ["LedgerError"],
        ["ReplayError"],
    )


def test_duplicate_scoped_approval_records_are_rejected() -> None:
    ledger_path = ROOT / ".local" / "not-created.sqlite3"
    assert not ledger_path.exists()
    analysis = AlignmentService(ROOT).analyze(
        provider=RuleProvider(ROOT), run_id="RUN-DUPLICATE-001"
    )
    records = _approved_records(analysis)
    records.append(records[0])
    with pytest.raises(ValidationError, match="approval records must be unique"):
        DecisionCommand(
            run_id=analysis.run_id,
            decision_owner_id="STK-SPONSOR",
            outcome="GO",
            selected_option_id="OPT-B",
            rationale="Duplicate evidence must fail.",
            approvals=records,
        )


def test_non_sponsor_cannot_own_final_decision(tmp_path: Path) -> None:
    ledger, analysis, digest = _make_run(tmp_path, "RUN-OWNER-001")
    _confirm(ledger, analysis, digest)
    command = DecisionCommand(
        run_id=analysis.run_id,
        decision_owner_id="STK-PRODUCT",
        outcome="GO",
        selected_option_id="OPT-B",
        rationale="Unauthorized ownership attempt.",
        approvals=_approved_records(analysis),
    )
    with pytest.raises(DecisionValidationError, match="executive sponsor"):
        ReviewService(ROOT, ledger).record_decision(command)


def test_go_rejects_refused_mandatory_approval(tmp_path: Path) -> None:
    ledger, analysis, digest = _make_run(tmp_path, "RUN-REFUSED-001")
    _confirm(ledger, analysis, digest)
    records = _approved_records(analysis)
    records[0] = {**records[0], "outcome": "REFUSED", "comment": "Not approved."}
    command = DecisionCommand(
        run_id=analysis.run_id,
        decision_owner_id="STK-SPONSOR",
        outcome="GO",
        selected_option_id="OPT-B",
        rationale="A refused approval cannot be bypassed.",
        approvals=records,
    )
    with pytest.raises(DecisionValidationError, match="refused"):
        ReviewService(ROOT, ledger).record_decision(command)
