from __future__ import annotations

import json
from pathlib import Path

from stakeholder_alignment_agent.domain.models import AlignmentAnalysis, CasePack

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"


def main() -> None:
    SCHEMAS.mkdir(parents=True, exist_ok=True)
    for filename, model in (
        ("case-pack.schema.json", CasePack),
        ("alignment-analysis.schema.json", AlignmentAnalysis),
    ):
        payload = model.model_json_schema()
        (SCHEMAS / filename).write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
