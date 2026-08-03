from __future__ import annotations

from pathlib import Path

import pytest

from stakeholder_alignment_agent.infrastructure.case_repository import (
    CaseIntegrityError,
    CaseRepository,
)

ROOT = Path(__file__).resolve().parents[1]


def test_repository_loads_frozen_case() -> None:
    pack = CaseRepository(ROOT).load()
    assert pack.case_id == "ATLAS-ALIGN-001"
    assert len(pack.statements) == 42
    assert len(pack.stakeholders) == 10


def test_runtime_cannot_open_answer_key() -> None:
    repository = CaseRepository(ROOT)
    with pytest.raises(CaseIntegrityError, match="evaluator-only"):
        repository._safe_case_path("case/expected/answer-key.json")


def test_path_traversal_is_rejected() -> None:
    repository = CaseRepository(ROOT)
    with pytest.raises(CaseIntegrityError, match="escapes"):
        repository._safe_case_path("../outside.txt")
