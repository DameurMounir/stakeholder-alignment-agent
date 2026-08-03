from __future__ import annotations

import json
from pathlib import Path

from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    pack = CaseRepository(ROOT).load()
    proposal = RuleProvider(ROOT).propose(pack)
    output = ROOT / "case" / "fixtures" / "provider-proposal.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(proposal.model_dump(mode="json"), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
