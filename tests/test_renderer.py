from __future__ import annotations

from pathlib import Path

import pytest

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.renderer import ExportNotAllowed, render_markdown
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.enums import AnalysisStatus

ROOT = Path(__file__).resolve().parents[1]


def test_export_is_blocked_before_confirmation() -> None:
    analysis = AlignmentService(ROOT).analyze(provider=RuleProvider(ROOT), run_id="RUN-EXPORT-001")
    with pytest.raises(ExportNotAllowed):
        render_markdown(
            analysis,
            status=AnalysisStatus.AWAITING_HUMAN_REVIEW,
            analysis_digest="a" * 64,
            decision=None,
        )


def test_confirmed_packet_marks_business_decision_not_recorded() -> None:
    analysis = AlignmentService(ROOT).analyze(provider=RuleProvider(ROOT), run_id="RUN-EXPORT-002")
    content = render_markdown(
        analysis,
        status=AnalysisStatus.CONFIRMED,
        analysis_digest="a" * 64,
        decision=None,
    )
    assert "Business decision: `NOT_RECORDED`" in content
    assert "Decision options — not ranked" in content
    assert "STMT-C-001" in content


def test_json_export_is_blocked_before_confirmation() -> None:
    from stakeholder_alignment_agent.application.renderer import render_json

    analysis = AlignmentService(ROOT).analyze(
        provider=RuleProvider(ROOT), run_id="RUN-EXPORT-JSON-001"
    )
    with pytest.raises(ExportNotAllowed):
        render_json(
            analysis,
            status=AnalysisStatus.AWAITING_HUMAN_REVIEW,
            analysis_digest="a" * 64,
            decision=None,
        )
