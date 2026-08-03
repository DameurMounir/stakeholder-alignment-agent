from __future__ import annotations

from datetime import datetime
from pathlib import Path

from stakeholder_alignment_agent.application.ports import AnalysisProvider
from stakeholder_alignment_agent.application.verification import verify_proposal
from stakeholder_alignment_agent.domain.models import AlignmentAnalysis
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository


class AlignmentService:
    def __init__(self, repo_root: Path) -> None:
        self._root = repo_root.resolve()
        self._repository = CaseRepository(self._root)

    def analyze(
        self,
        *,
        provider: AnalysisProvider,
        run_id: str,
        created_at: datetime | None = None,
    ) -> AlignmentAnalysis:
        pack = self._repository.load()
        proposal = provider.propose(pack)
        return verify_proposal(
            repo_root=self._root,
            pack=pack,
            proposal=proposal,
            run_id=run_id,
            created_at=created_at,
        )
