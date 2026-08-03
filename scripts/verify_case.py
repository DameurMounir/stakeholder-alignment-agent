from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "case"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify() -> None:
    manifest = load_json(CASE / "manifest.json")
    stakeholders = {
        item["id"] for item in load_json(CASE / "stakeholders.json")["stakeholders"]
    }
    topics = {item["id"] for item in load_json(CASE / "topics.json")["topics"]}
    statements = load_json(CASE / "statements.json")["statements"]

    seen: set[str] = set()
    for item in statements:
        statement_id = item["id"]
        if statement_id in seen:
            raise ValueError(f"duplicate statement id: {statement_id}")
        seen.add(statement_id)
        if item["stakeholder_id"] not in stakeholders:
            raise ValueError(f"unknown stakeholder: {item['stakeholder_id']}")
        if item["topic_id"] not in topics:
            raise ValueError(f"unknown topic: {item['topic_id']}")
        source = (ROOT / item["source_path"]).resolve()
        if CASE.resolve() not in source.parents:
            raise ValueError(f"source escapes case directory: {item['source_path']}")
        text = source.read_text(encoding="utf-8")
        if text.count(item["exact_quote"]) != 1:
            raise ValueError(f"quote must occur exactly once: {statement_id}")
        if f"## {statement_id}" not in text:
            raise ValueError(f"missing statement anchor: {statement_id}")

    for entry in manifest["files"]:
        path = (ROOT / entry["path"]).resolve()
        if CASE.resolve() not in path.parents and path != CASE.resolve():
            raise ValueError(f"manifest path escapes case directory: {entry['path']}")
        if sha256(path) != entry["sha256"]:
            raise ValueError(f"digest mismatch: {entry['path']}")

    expected = load_json(CASE / "expected" / "answer-key.json")
    if set(expected["expected_statement_ids"]) != seen:
        raise ValueError("answer-key statement ids do not match the frozen register")

    print(
        f"verified {len(manifest['files'])} files, {len(statements)} statements, "
        f"{len(stakeholders)} stakeholders, and {len(topics)} topics"
    )


if __name__ == "__main__":
    verify()
