from __future__ import annotations

import importlib.util
from pathlib import Path


def test_frozen_case_verifies() -> None:
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "verify_case", root / "scripts" / "verify_case.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.verify()
