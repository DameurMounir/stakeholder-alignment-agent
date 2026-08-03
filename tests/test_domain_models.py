from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from stakeholder_alignment_agent.domain.enums import AnalysisStatus
from stakeholder_alignment_agent.domain.models import AlignmentAnalysis, Stakeholder


def test_models_forbid_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        Stakeholder(
            id="STK-ONE",
            display_name="One",
            role="Role",
            authority_scopes=("CONSULT",),
            accountabilities=("scope",),
            personality_score=0.9,
        )


def test_analysis_requires_options_to_assess_every_issue() -> None:
    with pytest.raises(ValidationError):
        AlignmentAnalysis(
            run_id="RUN-001",
            case_id="ATLAS-ALIGN-001",
            artifact_digest="a" * 64,
            status=AnalysisStatus.AWAITING_HUMAN_REVIEW,
            created_at=datetime.now(UTC),
            issues=(),
            options=(),
            approval_requirements=(),
            limitations=("Human authority retained.",),
            forbidden="value",
        )
