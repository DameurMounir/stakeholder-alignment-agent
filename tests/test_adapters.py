from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from stakeholder_alignment_agent.adapters.fixture import FixtureProvider
from stakeholder_alignment_agent.adapters.openai import OpenAIProvider
from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository

ROOT = Path(__file__).resolve().parents[1]


class FakeResponses:
    def __init__(self, parsed: object) -> None:
        self.parsed = parsed
        self.kwargs: dict[str, object] = {}

    def parse(self, **kwargs: object) -> object:
        self.kwargs = kwargs
        return SimpleNamespace(output_parsed=self.parsed)


class FakeClient:
    def __init__(self, parsed: object) -> None:
        self.responses = FakeResponses(parsed)


def test_fixture_matches_rule_proposal() -> None:
    pack = CaseRepository(ROOT).load()
    assert FixtureProvider(ROOT).propose(pack) == RuleProvider(ROOT).propose(pack)


def test_openai_adapter_is_typed_and_has_no_tools() -> None:
    pack = CaseRepository(ROOT).load()
    expected = RuleProvider(ROOT).propose(pack)
    client = FakeClient(expected)
    result = OpenAIProvider(client, model="test-model").propose(pack)
    assert result == expected
    assert "tools" not in client.responses.kwargs
    assert client.responses.kwargs["text_format"].__name__ == "ProviderAnalysisProposal"
