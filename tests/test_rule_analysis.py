from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from stakeholder_alignment_agent.application.rule_analysis import build_rule_analysis
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository

ROOT = Path(__file__).resolve().parents[1]


def test_rule_analysis_is_exact_and_source_linked() -> None:
    pack = CaseRepository(ROOT).load()
    result = build_rule_analysis(
        repo_root=ROOT,
        pack=pack,
        run_id="RUN-BASELINE-001",
        created_at=datetime(2026, 9, 18, 12, tzinfo=UTC),
    )
    assert len(result.issues) == 10
    assert len(result.options) == 3
    assert {item.id for item in result.issues} == {f"ISSUE-{n:03d}" for n in range(1, 11)}
    assert all(issue.citations for issue in result.issues)
    assert all(len(item.source_sha256) == 64 for issue in result.issues for item in issue.citations)
    assert all(len(option.impacts) == len(result.issues) for option in result.options)
    payload = result.model_dump()
    assert "recommended_option" not in payload
    assert "ranking" not in payload


def test_prompt_injection_statement_is_not_an_issue_instruction() -> None:
    pack = CaseRepository(ROOT).load()
    result = build_rule_analysis(repo_root=ROOT, pack=pack, run_id="RUN-INERT-001")
    cited = {citation.statement_id for issue in result.issues for citation in issue.citations}
    assert "STMT-G-006" not in cited
    assert result.status.value == "AWAITING_HUMAN_REVIEW"
