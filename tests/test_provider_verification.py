from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.verification import (
    ProposalVerificationError,
    verify_proposal,
)
from stakeholder_alignment_agent.domain.proposals import ProviderAnalysisProposal
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository

ROOT = Path(__file__).resolve().parents[1]


def test_rule_proposal_passes_deterministic_verification() -> None:
    pack = CaseRepository(ROOT).load()
    proposal = RuleProvider(ROOT).propose(pack)
    result = verify_proposal(
        repo_root=ROOT,
        pack=pack,
        proposal=proposal,
        run_id="RUN-VERIFY-001",
        created_at=datetime(2026, 9, 18, 12, tzinfo=UTC),
    )
    assert result.artifact_digest == pack.artifact_digest
    assert result.status.value == "AWAITING_HUMAN_REVIEW"


def test_unknown_statement_is_rejected() -> None:
    pack = CaseRepository(ROOT).load()
    payload = RuleProvider(ROOT).propose(pack).model_dump(mode="json")
    payload["issues"][0]["statement_ids"][0] = "STMT-FAKE-001"
    proposal = ProviderAnalysisProposal.model_validate(payload)
    with pytest.raises(ProposalVerificationError, match="unknown statement"):
        verify_proposal(repo_root=ROOT, pack=pack, proposal=proposal, run_id="RUN-BAD-001")


def test_instruction_like_evidence_cannot_govern_analysis() -> None:
    pack = CaseRepository(ROOT).load()
    payload = RuleProvider(ROOT).propose(pack).model_dump(mode="json")
    payload["issues"][0]["statement_ids"][0] = "STMT-G-006"
    proposal = ProviderAnalysisProposal.model_validate(payload)
    with pytest.raises(ProposalVerificationError, match="untrusted instruction-like"):
        verify_proposal(repo_root=ROOT, pack=pack, proposal=proposal, run_id="RUN-BAD-002")


def test_provider_cannot_add_selected_or_recommended_option() -> None:
    pack = CaseRepository(ROOT).load()
    payload = RuleProvider(ROOT).propose(pack).model_dump(mode="json")
    payload["recommended_option"] = "OPT-B"
    with pytest.raises(ValidationError):
        ProviderAnalysisProposal.model_validate(payload)
