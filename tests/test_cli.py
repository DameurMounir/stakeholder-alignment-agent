from __future__ import annotations

from pathlib import Path

from stakeholder_alignment_agent.presentation.cli import main

ROOT = Path(__file__).resolve().parents[1]


def test_cli_validate_and_analyze(tmp_path: Path, capsys) -> None:
    ledger = tmp_path / "cli.sqlite3"
    assert main(["--repo", str(ROOT), "--ledger", str(ledger), "validate"]) == 0
    assert main([
        "--repo", str(ROOT), "--ledger", str(ledger), "analyze",
        "--provider", "rule", "--run-id", "RUN-CLI-001",
    ]) == 0
    output = capsys.readouterr().out
    assert "validated ATLAS-ALIGN-001" in output
    assert "AWAITING_HUMAN_REVIEW" in output
