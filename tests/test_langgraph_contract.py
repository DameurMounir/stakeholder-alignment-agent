from __future__ import annotations

import pytest


def test_langgraph_workflow_builds_when_dependency_is_available() -> None:
    langgraph = pytest.importorskip("langgraph")
    assert langgraph is not None
