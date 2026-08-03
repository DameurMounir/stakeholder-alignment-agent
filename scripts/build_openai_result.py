from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_JSON = ROOT / "evaluation" / "results" / "openai-adapter.json"
OUTPUT_MD = ROOT / "evaluation" / "results" / "openai-adapter.md"


def main() -> None:
    payload = {
        "adapter": "openai",
        "case_id": "ATLAS-ALIGN-001",
        "status": "NOT_RUN",
        "reason": "No live provider call is part of the public release evidence.",
        "implemented": True,
        "fake_client_contract_tested": True,
        "tools_enabled": False,
        "human_decision_authority_retained": True,
    }
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    OUTPUT_MD.write_text(
        "# OpenAI adapter evaluation\n\n"
        "**Status: `NOT_RUN`.**\n\n"
        "The typed adapter is implemented and fake-client tested, but this public release "
        "does not present a live-provider quality result. The adapter exposes no tools and "
        "cannot confirm analysis, approve a control, select an option, or record a decision.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
