from __future__ import annotations

import json
from pathlib import Path

import pytest

from stakeholder_alignment_agent.presentation.cli import _provider, main

ROOT = Path(__file__).resolve().parents[1]


def _base_args(ledger: Path) -> list[str]:
    return ["--repo", str(ROOT), "--ledger", str(ledger)]


def test_cli_executes_confirm_decide_and_export_vertical(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger = tmp_path / "vertical.sqlite3"
    run_id = "RUN-CLI-VERTICAL-001"

    assert main([*_base_args(ledger), "analyze", "--provider", "rule", "--run-id", run_id]) == 0
    analysis_summary = json.loads(capsys.readouterr().out)
    assert analysis_summary["status"] == "AWAITING_HUMAN_REVIEW"

    assert main([*_base_args(ledger), "issue-review", "--run-id", run_id]) == 0
    token = json.loads(capsys.readouterr().out)
    assert token["run_id"] == run_id

    assert (
        main(
            [
                *_base_args(ledger),
                "review",
                "--run-id",
                run_id,
                "--action",
                "CONFIRM",
                "--actor-id",
                "USR-REVIEWER-CLI",
                "--comment",
                "Confirmed through the command-line vertical.",
                "--nonce",
                token["nonce"],
                "--artifact-digest",
                token["artifact_digest"],
                "--analysis-digest",
                token["analysis_digest"],
            ]
        )
        == 0
    )
    assert capsys.readouterr().out.strip() == "CONFIRMED"

    assert main([*_base_args(ledger), "show", "--run-id", run_id]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["status"] == "CONFIRMED"
    assert shown["decision"] is None

    approvals = [
        {
            "stakeholder_id": item["stakeholder_id"],
            "authority_scope": item["authority_scope"],
            "approver_id": f"USR-{item['stakeholder_id']}",
            "outcome": "APPROVED",
            "comment": "Approved through the synthetic command-line demonstration.",
        }
        for item in shown["analysis"]["approval_requirements"]
    ]
    command_path = tmp_path / "decision.json"
    command_path.write_text(
        json.dumps(
            {
                "run_id": run_id,
                "decision_owner_id": "STK-SPONSOR",
                "outcome": "GO",
                "selected_option_id": "OPT-B",
                "rationale": "The human sponsor selected the bounded pilot.",
                "approvals": approvals,
            }
        ),
        encoding="utf-8",
    )
    assert main([*_base_args(ledger), "record-decision", "--file", str(command_path)]) == 0
    decision = json.loads(capsys.readouterr().out)
    assert decision["selected_option_id"] == "OPT-B"

    markdown = tmp_path / "packet.md"
    json_packet = tmp_path / "packet.json"
    assert (
        main(
            [
                *_base_args(ledger),
                "export",
                "--run-id",
                run_id,
                "--format",
                "markdown",
                "--output",
                str(markdown),
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert "Human decision record" in markdown.read_text(encoding="utf-8")

    assert (
        main(
            [
                *_base_args(ledger),
                "export",
                "--run-id",
                run_id,
                "--format",
                "json",
                "--output",
                str(json_packet),
            ]
        )
        == 0
    )
    capsys.readouterr()
    packet = json.loads(json_packet.read_text(encoding="utf-8"))
    assert packet["review_status"] == "CONFIRMED"
    assert packet["business_decision"]["outcome"] == "GO"


def test_cli_fixture_adapter_and_provider_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    ledger = tmp_path / "fixture.sqlite3"
    assert (
        main(
            [
                *_base_args(ledger),
                "analyze",
                "--provider",
                "fixture",
                "--run-id",
                "RUN-CLI-FIXTURE-001",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["status"] == "AWAITING_HUMAN_REVIEW"

    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    with pytest.raises(ValueError, match="OPENAI_MODEL"):
        _provider("openai", ROOT)
    with pytest.raises(ValueError, match="unsupported provider"):
        _provider("other", ROOT)
