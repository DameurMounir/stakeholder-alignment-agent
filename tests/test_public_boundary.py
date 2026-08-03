from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_scanner():
    path = ROOT / "scripts" / "scan_public_boundary.py"
    spec = importlib.util.spec_from_file_location("scan_public_boundary", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_current_public_tree_contains_no_forbidden_private_material() -> None:
    assert _load_scanner().scan(history=False) == 0
