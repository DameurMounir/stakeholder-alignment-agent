from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from stakeholder_alignment_agent.adapters.fixture import FixtureProvider
from stakeholder_alignment_agent.adapters.openai import OpenAIProvider
from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository

ROOT = Path(__file__).resolve().parents[1]


class FakeResponses:
    def __init__(self, parsed: object) -> None:
        self.parsed = parsed

    def parse(self, **_: object) -> object:
        return SimpleNamespace(output_parsed=self.parsed)


class FakeClient:
    def __init__(self, parsed: object) -> None:
        self.responses = FakeResponses(parsed)


def test_adapter_names_and_dict_parsing() -> None:
    pack = CaseRepository(ROOT).load()
    proposal = RuleProvider(ROOT).propose(pack)
    assert RuleProvider(ROOT).name == "rule"
    assert FixtureProvider(ROOT).name == "fixture"
    assert OpenAIProvider(FakeClient(proposal), model="test-model").name == "openai"
    parsed = OpenAIProvider(
        FakeClient(proposal.model_dump(mode="json")), model="test-model"
    ).propose(pack)
    assert parsed == proposal


def test_openai_adapter_rejects_empty_model_and_empty_parse() -> None:
    pack = CaseRepository(ROOT).load()
    with pytest.raises(ValueError, match="model is required"):
        OpenAIProvider(FakeClient({}), model=" ")
    with pytest.raises(ValueError, match="parsed proposal"):
        OpenAIProvider(FakeClient(None), model="test-model").propose(pack)


def test_rule_adapter_rejects_missing_configuration(tmp_path: Path) -> None:
    pack = CaseRepository(ROOT).load()
    with pytest.raises(ValueError, match="invalid rule configuration"):
        RuleProvider(tmp_path).propose(pack)
