from __future__ import annotations

import json
from pathlib import Path

from stakeholder_alignment_agent.domain.models import CasePack
from stakeholder_alignment_agent.domain.proposals import ProviderAnalysisProposal


class FixtureProvider:
    """Stable offline adapter used for integration and failure-path tests."""

    def __init__(self, repo_root: Path) -> None:
        self._path = (
            repo_root.resolve() / "case" / "fixtures" / "provider-proposal.json"
        ).resolve()

    @property
    def name(self) -> str:
        return "fixture"

    def propose(self, pack: CasePack) -> ProviderAnalysisProposal:
        payload = json.loads(self._path.read_text(encoding="utf-8"))
        return ProviderAnalysisProposal.model_validate(payload)
