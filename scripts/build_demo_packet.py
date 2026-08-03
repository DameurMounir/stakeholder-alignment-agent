from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.renderer import render_json, render_markdown
from stakeholder_alignment_agent.application.review_service import ReviewService
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.enums import (
    AnalysisStatus,
    ApprovalOutcome,
    DecisionOutcome,
    ReviewAction,
)
from stakeholder_alignment_agent.domain.models import AlignmentAnalysis
from stakeholder_alignment_agent.domain.review import (
    ApprovalRecord,
    DecisionCommand,
    ReviewCommand,
)
from stakeholder_alignment_agent.infrastructure.ledger import SQLiteLedger

ROOT = Path(__file__).resolve().parents[1]


def _approval_payloads(analysis: AlignmentAnalysis) -> tuple[ApprovalRecord, ...]:
    conditions: dict[str, tuple[ApprovalOutcome, tuple[str, ...]]] = {
        "STK-COMPLIANCE": (
            ApprovalOutcome.CONDITIONAL,
            ("Deploy approved consent and controller wording before pilot traffic.",),
        ),
        "STK-ENGINEERING": (
            ApprovalOutcome.CONDITIONAL,
            ("Attach the vendor certificate and monitoring runbook before activation.",),
        ),
        "STK-OPS": (
            ApprovalOutcome.CONDITIONAL,
            ("Stop promotion when the manual-review queue exceeds the agreed threshold.",),
        ),
    }
    approvals: list[ApprovalRecord] = []
    for requirement in analysis.approval_requirements:
        outcome, scoped_conditions = conditions.get(
            requirement.stakeholder_id,
            (ApprovalOutcome.APPROVED, ()),
        )
        approvals.append(
            ApprovalRecord(
                stakeholder_id=requirement.stakeholder_id,
                authority_scope=requirement.authority_scope,
                approver_id=f"USR-{requirement.stakeholder_id}",
                outcome=outcome,
                comment="Recorded by the named authority for the fictional demonstration.",
                conditions=scoped_conditions,
            )
        )
    return tuple(approvals)


def build(output_dir: Path) -> tuple[Path, Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    run_id = "RUN-PUBLIC-DEMO-001"
    with TemporaryDirectory(prefix="stakeholder-alignment-demo-") as temporary:
        ledger = SQLiteLedger(Path(temporary) / "demo.sqlite3")
        analysis = AlignmentService(ROOT).analyze(
            provider=RuleProvider(ROOT),
            run_id=run_id,
            created_at=datetime(2026, 8, 3, 12, tzinfo=UTC),
        )
        digest = ledger.save_analysis(analysis)
        token = ledger.issue_review_token(
            run_id,
            nonce="nonce-public-demo-review-000001",
            issued_at=datetime(2026, 8, 3, 12, 30, tzinfo=UTC),
        )
        ledger.apply_review(
            ReviewCommand(
                run_id=run_id,
                action=ReviewAction.CONFIRM,
                actor_id="USR-FACILITATOR-001",
                comment="Confirmed as an accurate source-linked analysis of the frozen case.",
                nonce=token.nonce,
                artifact_digest=analysis.artifact_digest,
                analysis_digest=digest,
            ),
            reviewed_at=datetime(2026, 8, 3, 12, 45, tzinfo=UTC),
        )
        decision_command = DecisionCommand(
            run_id=run_id,
            decision_owner_id="STK-SPONSOR",
            outcome=DecisionOutcome.CONDITIONAL_GO,
            selected_option_id="OPT-B",
            rationale=(
                "The sponsor selected the controlled ten-percent pilot after the five scoped "
                "authorities recorded their positions. Promotion remains a separate human decision."
            ),
            open_conditions=(
                "Close approved legal wording before pilot traffic.",
                "Attach vendor-certificate and monitoring evidence.",
                "Stop promotion if the manual-review queue exceeds the agreed threshold.",
            ),
            approvals=_approval_payloads(analysis),
        )
        decision_path = output_dir / "decision-command.json"
        decision_path.write_text(
            json.dumps(decision_command.model_dump(mode="json"), indent=2, sort_keys=True)
            + "\n",
            encoding="utf-8",
        )
        record = ReviewService(ROOT, ledger).record_decision(
            decision_command,
            recorded_at=datetime(2026, 8, 3, 13, tzinfo=UTC),
        )
        markdown_path = output_dir / "human-confirmed-alignment-packet.md"
        json_path = output_dir / "human-confirmed-alignment-packet.json"
        markdown_path.write_text(
            render_markdown(
                analysis,
                status=AnalysisStatus.CONFIRMED,
                analysis_digest=digest,
                decision=record,
            ),
            encoding="utf-8",
        )
        json_path.write_text(
            render_json(
                analysis,
                status=AnalysisStatus.CONFIRMED,
                analysis_digest=digest,
                decision=record,
            ),
            encoding="utf-8",
        )
    return decision_path, markdown_path, json_path


def main() -> None:
    paths = build(ROOT / "examples")
    print("generated " + ", ".join(path.relative_to(ROOT).as_posix() for path in paths))


if __name__ == "__main__":
    main()
