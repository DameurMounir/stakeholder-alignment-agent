from __future__ import annotations

import argparse
import json
import os
from collections.abc import Sequence
from pathlib import Path

from stakeholder_alignment_agent.adapters.fixture import FixtureProvider
from stakeholder_alignment_agent.adapters.rule import RuleProvider
from stakeholder_alignment_agent.application.ports import AnalysisProvider
from stakeholder_alignment_agent.application.renderer import render_json, render_markdown
from stakeholder_alignment_agent.application.review_service import ReviewService
from stakeholder_alignment_agent.application.service import AlignmentService
from stakeholder_alignment_agent.domain.review import DecisionCommand, ReviewCommand
from stakeholder_alignment_agent.infrastructure.case_repository import CaseRepository
from stakeholder_alignment_agent.infrastructure.ledger import SQLiteLedger


def _provider(name: str, root: Path) -> AnalysisProvider:
    if name == "rule":
        return RuleProvider(root)
    if name == "fixture":
        return FixtureProvider(root)
    if name == "openai":
        model = os.environ.get("OPENAI_MODEL", "").strip()
        if not model:
            raise ValueError("OPENAI_MODEL is required for the openai provider")
        from openai import OpenAI

        from stakeholder_alignment_agent.adapters.openai import OpenAIProvider

        return OpenAIProvider(OpenAI(), model=model)
    raise ValueError(f"unsupported provider: {name}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stakeholder-alignment-agent")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--ledger", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("validate")

    analyze = commands.add_parser("analyze")
    analyze.add_argument("--provider", choices=("rule", "fixture", "openai"), default="rule")
    analyze.add_argument("--run-id", required=True)

    show = commands.add_parser("show")
    show.add_argument("--run-id", required=True)

    token = commands.add_parser("issue-review")
    token.add_argument("--run-id", required=True)

    review = commands.add_parser("review")
    review.add_argument("--run-id", required=True)
    review.add_argument(
        "--action",
        choices=("CONFIRM", "REQUEST_REVISION", "REJECT"),
        required=True,
    )
    review.add_argument("--actor-id", required=True)
    review.add_argument("--comment", required=True)
    review.add_argument("--nonce", required=True)
    review.add_argument("--artifact-digest", required=True)
    review.add_argument("--analysis-digest", required=True)

    decision = commands.add_parser("record-decision")
    decision.add_argument("--file", type=Path, required=True)

    export = commands.add_parser("export")
    export.add_argument("--run-id", required=True)
    export.add_argument("--format", choices=("json", "markdown"), default="markdown")
    export.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.repo.resolve()
    ledger_path = (args.ledger or root / ".local" / "alignment.sqlite3").resolve()
    ledger = SQLiteLedger(ledger_path)

    if args.command == "validate":
        pack = CaseRepository(root).load()
        print(f"validated {pack.case_id} with {len(pack.statements)} statements")
        return 0

    if args.command == "analyze":
        result = AlignmentService(root).analyze(
            provider=_provider(args.provider, root), run_id=args.run_id
        )
        digest = ledger.save_analysis(result)
        print(
            json.dumps(
                {
                    "run_id": result.run_id,
                    "status": result.status.value,
                    "analysis_digest": digest,
                },
                indent=2,
            )
        )
        return 0

    if args.command == "show":
        analysis, digest, status = ledger.load_analysis(args.run_id)
        decision = ledger.load_decision(args.run_id)
        print(
            json.dumps(
                {
                    "status": status.value,
                    "analysis_digest": digest,
                    "analysis": analysis.model_dump(mode="json"),
                    "decision": (
                        None if decision is None else decision[0].model_dump(mode="json")
                    ),
                },
                indent=2,
            )
        )
        return 0

    review_service = ReviewService(root, ledger)
    if args.command == "issue-review":
        print(review_service.issue_token(args.run_id).model_dump_json(indent=2))
        return 0

    if args.command == "review":
        command = ReviewCommand(
            run_id=args.run_id,
            action=args.action,
            actor_id=args.actor_id,
            comment=args.comment,
            nonce=args.nonce,
            artifact_digest=args.artifact_digest,
            analysis_digest=args.analysis_digest,
        )
        print(review_service.review(command))
        return 0

    if args.command == "record-decision":
        payload = json.loads(args.file.read_text(encoding="utf-8"))
        record = review_service.record_decision(DecisionCommand.model_validate(payload))
        print(record.model_dump_json(indent=2))
        return 0

    if args.command == "export":
        analysis, digest, status = ledger.load_analysis(args.run_id)
        loaded_decision = ledger.load_decision(args.run_id)
        decision_record = None if loaded_decision is None else loaded_decision[0]
        content = (
            render_json(
                analysis,
                status=status,
                analysis_digest=digest,
                decision=decision_record,
            )
            if args.format == "json"
            else render_markdown(
                analysis,
                status=status,
                analysis_digest=digest,
                decision=decision_record,
            )
        )
        suffix = "json" if args.format == "json" else "md"
        output = args.output or root / "outputs" / f"{args.run_id}.{suffix}"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8")
        print(output)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
