from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_builder():
    path = ROOT / "scripts" / "build_demo_packet.py"
    spec = importlib.util.spec_from_file_location("build_demo_packet", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_demo_packet_is_human_owned_and_source_linked(tmp_path: Path) -> None:
    _, markdown_path, json_path = _load_builder().build(tmp_path)
    packet = json.loads(json_path.read_text(encoding="utf-8"))
    assert packet["review_status"] == "CONFIRMED"
    assert packet["business_decision"]["decision_owner_id"] == "STK-SPONSOR"
    assert packet["business_decision"]["selected_option_id"] == "OPT-B"
    assert packet["business_decision"]["outcome"] == "CONDITIONAL_GO"
    assert len(packet["business_decision"]["approvals"]) == 5
    markdown = markdown_path.read_text(encoding="utf-8")
    assert "Decision options — not ranked" in markdown
    assert "STMT-G-006" not in markdown
