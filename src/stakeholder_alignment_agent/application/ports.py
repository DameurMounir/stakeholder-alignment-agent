from __future__ import annotations

from typing import Protocol

from stakeholder_alignment_agent.domain.models import CasePack
from stakeholder_alignment_agent.domain.proposals import ProviderAnalysisProposal


class AnalysisProvider(Protocol):
    @property
    def name(self) -> str: ...

    def propose(self, pack: CasePack) -> ProviderAnalysisProposal: ...
