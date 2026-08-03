from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from stakeholder_alignment_agent.domain.models import CasePack
from stakeholder_alignment_agent.domain.proposals import ProviderAnalysisProposal


class RuleProvider:
    """Transparent, provider-free adapter tuned to the frozen public case."""

    def __init__(self, repo_root: Path) -> None:
        self._root = repo_root.resolve()

    @property
    def name(self) -> str:
        return "rule"

    def propose(self, pack: CasePack) -> ProviderAnalysisProposal:
        path = (self._root / "config" / "rule-baseline.json").resolve()
        config_root = (self._root / "config").resolve()
        if config_root not in path.parents or not path.is_file() or path.is_symlink():
            raise ValueError("invalid rule configuration")
        payload: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        proposal = {
            "case_id": payload["case_id"],
            "issues": [
                {
                    "id": item["id"],
                    "topic_id": item["topic_id"],
                    "type": item["type"],
                    "severity": item["severity"],
                    "summary": item["summary"],
                    "decision_question": item["decision_question"],
                    "statement_ids": item["statement_ids"],
                }
                for item in payload["issues"]
            ],
            "options": [
                {
                    "id": item["id"],
                    "label": item["label"],
                    "description": item["description"],
                    "conditions": item["conditions"],
                    "impacts": [
                        {"issue_id": key, "impact": value[0], "explanation": value[1]}
                        for key, value in item["impacts"].items()
                    ],
                }
                for item in payload["options"]
            ],
            "approval_requirements": [
                {
                    "stakeholder_id": item["stakeholder_id"],
                    "authority_scope": item["authority_scope"],
                    "statement_ids": item["statement_ids"],
                }
                for item in payload["approval_requirements"]
            ],
        }
        return ProviderAnalysisProposal.model_validate(proposal)
